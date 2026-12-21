import os
import jsonschema
import logging
import re
from celery import Celery
from celery.exceptions import SoftTimeLimitExceeded

from src.config import SCHEMA
from src.audio_engine import generate_all_voiceovers
from src.ffmpeg_engine import compile_video
from src.youtube_publisher import upload_video as youtube_upload
from src.tiktok_publisher import upload_video as tiktok_upload
from src.instagram_publisher import upload_video as instagram_upload
from src.twitter_publisher import upload_video as twitter_upload
from src.ingestion_engine import fetch_wikipedia_summary
from src.llm_engine import generate_script_from_text, compose_scene_visual_prompt
from src.analytics_engine import fetch_platform_analytics
from src.image_engine import generate_image_from_prompt

logger = logging.getLogger(__name__)


def sanitize_topic(topic: str) -> str:
    """
    Sanitizes user input to create a safe project ID string.
    Removes non-alphanumeric characters, converts to lowercase, and limits length.
    """
    if not topic or not isinstance(topic, str):
        return "default_project"

    sanitized = re.sub(r"[^a-zA-Z0-9]", "_", topic.strip().lower())
    # Collapse multiple underscores
    sanitized = re.sub(r"_+", "_", sanitized).strip("_")

    # Boundary: Ensure it's not empty after sanitization and limit length
    if not sanitized:
        return "default_project"

    return sanitized[:50]


def async_queue_wrapper(func):
    """
    Decorator to wrap Celery tasks and provide a standardized error-handling
    boundary for asynchronous queues.
    """
    import functools
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except SoftTimeLimitExceeded:
            logger.error(f"Task {func.__name__} timed out. Celery SoftTimeLimitExceeded caught.")
            return {
                "status": "error",
                "message": "Task execution exceeded soft time limit."
            }
        except Exception as e:
            logger.error(f"Task {func.__name__} failed unexpectedly: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}
    return wrapper


# Configure Celery to use Redis (defaults to localhost:6379, typical for Docker setups)
redis_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")

celery_app = Celery("video_pipeline", broker=redis_url, backend=redis_url)



@celery_app.task(name="run_video_pipeline_task", soft_time_limit=300, time_limit=360)
@async_queue_wrapper
def run_pipeline_task(
    topic: str,
    skip_upload: bool,
    style_preset: str = None,
    canvas_format=None,
    platforms=None,
    global_music_volume_db=None,
    transition_duration=None,
):
    """
    Executes the end-to-end video pipeline as a distributed Celery task.
    Implements a 5 minute soft timeout to catch FFmpeg hanging processes safely.

    canvas_format/platforms are explicit dashboard overrides: when provided
    (not None), they replace the LLM-generated config values so user
    selections survive end-to-end. None keeps the LLM-generated values.
    """
    logger.info(
        f"Celery Task: Initiating autonomous end-to-end generation for topic: '{topic}'"
    )

    project_id = sanitize_topic(topic)

    # 1a. Analytics Polling
    analytics_data = fetch_platform_analytics(project_id)
    feedback_summary = analytics_data.get("feedback_summary")

    # 1b. Ingestion
    raw_text = fetch_wikipedia_summary(topic)

    # 1c. LLM Structure with Feedback Loop
    config = generate_script_from_text(
        raw_text,
        project_id=project_id,
        analytics_feedback=feedback_summary,
        style_preset=style_preset,
    )
    jsonschema.validate(instance=config, schema=SCHEMA)

    # 1c-override. Explicit dashboard selections win over LLM defaults.
    if canvas_format is not None:
        config["canvas_format"] = (
            [canvas_format] if isinstance(canvas_format, str) else list(canvas_format)
        )
    if platforms is not None:
        config["platforms"] = (
            [platforms] if isinstance(platforms, str) else list(platforms)
        )
    if global_music_volume_db is not None:
        try:
            ducking = float(global_music_volume_db)
        except (TypeError, ValueError):
            ducking = None
        if ducking is not None:
            config["global_music_volume_db"] = max(-30.0, min(-6.0, ducking))
    if transition_duration is not None:
        try:
            td = float(transition_duration)
        except (TypeError, ValueError):
            td = None
        if td is not None:
            config["transition_duration"] = max(0.0, min(2.0, td))

    # 1c. Image Generation
    logger.info("Generating visual assets...")
    fmt_cfg = config.get("canvas_format", ["landscape"])
    if isinstance(fmt_cfg, str):
        fmt_cfg = [fmt_cfg]
    primary_fmt = (
        "landscape" if "landscape" in fmt_cfg else (fmt_cfg[0] if fmt_cfg else "landscape")
    )
    for scene in config.get("scenes", []):
        image_path = scene.get("image_path")
        if image_path and not os.path.exists(image_path):
            composite_prompt = compose_scene_visual_prompt(
                scene,
                config.get("visual_style_anchor"),
                canvas_format=primary_fmt,
            )
            negative_prompt = scene.get("negative_prompt") or config.get(
                "negative_prompt"
            )
            generate_image_from_prompt(
                composite_prompt,
                image_path,
                negative_prompt=negative_prompt,
                style_anchor=None,
                canvas_format=primary_fmt,
            )

    # 2: Generate TTS audio clips
    logger.info("Checking and generating voiceovers...")
    generate_all_voiceovers(config)

    # 3: Compile video
    base_output_path = f"assets/exports/{project_id}.mp4"
    os.makedirs(os.path.dirname(base_output_path), exist_ok=True)

    canvas_formats = config.get("canvas_format", ["landscape"])
    if isinstance(canvas_formats, str):
        canvas_formats = [canvas_formats]

    output_paths = []
    for fmt in canvas_formats:
        fmt_output_path = base_output_path.replace(".mp4", f"_{fmt}.mp4")
        logger.info(f"Compiling video to {fmt_output_path}...")
        compile_video(config, output_path=fmt_output_path, canvas_format=fmt)
        output_paths.append(fmt_output_path)

    # 4: Upload to platforms (if not skipped)
    if not skip_upload:
        platforms = config.get("platforms", ["youtube"])
        metadata = config.get("youtube_metadata", {})
        for platform in platforms:
            upload_target = output_paths[0]
            if platform in ["tiktok", "instagram"] and "portrait" in canvas_formats:
                upload_target = next(
                    (p for p in output_paths if "portrait" in p), upload_target
                )
            elif platform == "youtube" and "landscape" in canvas_formats:
                upload_target = next(
                    (p for p in output_paths if "landscape" in p), upload_target
                )

            logger.info(f"Initiating {platform} upload using {upload_target}...")
            if platform == "youtube":
                youtube_upload(upload_target, metadata)
            elif platform == "tiktok":
                tiktok_upload(upload_target, metadata)
            elif platform == "instagram":
                instagram_upload(upload_target, metadata)
            elif platform == "twitter":
                twitter_upload(upload_target, metadata)
    else:
        logger.info("Skipping uploads as requested.")

    logger.info(
        f"Pipeline Celery execution completed successfully for topic '{topic}'."
    )
    return {"status": "success", "topic": topic, "videos": output_paths}


@celery_app.task(name="transition_order_status", soft_time_limit=60, time_limit=90)
def transition_order_status(order_id: str, new_status: str):
    logger.info(f"Transitioning order {order_id} to status {new_status}")
    try:
        # Simulate network request to an upstream ERP or DB
        import time
        time.sleep(1)
        return {"status": "success", "order_id": order_id, "new_status": new_status}
    except SoftTimeLimitExceeded:
        logger.error(f"Task transition_order_status timed out for order '{order_id}'.")
        return {"status": "error", "message": "Task execution exceeded soft time limit."}
    except Exception as e:
        logger.error(f"Task transition_order_status failed: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}
