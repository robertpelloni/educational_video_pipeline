import os
import json
import jsonschema

SCHEMA = {
    "type": "object",
    "properties": {
        "project_id": {"type": "string"},
        "canvas_format": {
            "anyOf": [
                {"type": "string", "enum": ["landscape", "portrait"]},
                {
                    "type": "array",
                    "items": {"type": "string", "enum": ["landscape", "portrait"]},
                },
            ]
        },
        "background_music": {"type": "string"},
        "global_music_volume_db": {"type": "number"},
        "transition_duration": {"type": ["number", "null"]},
        "visual_style_anchor": {"type": ["string", "null"]},
        "negative_prompt": {"type": ["string", "null"]},
        "color_palette": {"type": ["string", "null"]},
        "artistic_medium": {"type": ["string", "null"]},
        "audience_reading_level": {
            "type": ["string", "null"],
            "enum": ["elementary", "general_public", "academic_specialist", None],
        },
        "scenes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "sequence": {"type": "integer"},
                    "text": {"type": "string"},
                    "visual_prompt": {"type": ["string", "null"]},
                    "visual_style_anchor": {"type": ["string", "null"]},
                    "negative_prompt": {"type": ["string", "null"]},
                    "lighting_setup": {"type": ["string", "null"]},
                    "camera_angle": {"type": ["string", "null"]},
                    "camera_motion": {"type": ["string", "null"]},
                    "color_palette": {"type": ["string", "null"]},
                    "artistic_medium": {"type": ["string", "null"]},
                    "focal_point": {"type": ["string", "null"]},
                    "pacing_tempo": {"type": ["string", "null"]},
                    "voice_tone": {"type": ["string", "null"]},
                    "depth_of_field": {"type": ["string", "null"]},
                    "atmospheric_mood": {"type": ["string", "null"]},
                    "subject_consistency_tag": {"type": ["string", "null"]},
                    "audience_reading_level": {
                        "type": ["string", "null"],
                        "enum": [
                            "elementary",
                            "general_public",
                            "academic_specialist",
                            None,
                        ],
                    },
                    "emphasis_keywords": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "image_path": {"type": "string"},
                    "voiceover_path": {"type": "string"},
                    "choices": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "label": {"type": "string"},
                                "target_sequence": {"type": "integer"},
                            },
                            "required": ["label", "target_sequence"],
                        },
                    },
                },
                "required": ["sequence", "text", "image_path", "voiceover_path"],
            },
        },
        "platforms": {
            "type": "array",
            "items": {
                "type": "string",
                "enum": ["youtube", "tiktok", "instagram", "twitter"],
            },
            "default": ["youtube"],
        },
        "youtube_metadata": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "description": {"type": "string"},
                "tags": {"type": "array", "items": {"type": "string"}},
                "category_id": {"type": "string"},
            },
            "required": ["title", "description", "tags", "category_id"],
        },
    },
    "required": [
        "project_id",
        "canvas_format",
        "background_music",
        "global_music_volume_db",
        "scenes",
        "youtube_metadata",
    ],
}


def load_config(file_path):
    """
    Loads and validates a job execution schema configuration file.
    Dynamically resolves relative paths in the configuration relative to
    the directory containing the configuration file itself.

    Args:
        file_path (str): The path to the configuration JSON file.

    Returns:
        dict: The parsed and validated configuration with absolute paths.

    Raises:
        json.JSONDecodeError: If the file is not valid JSON.
        jsonschema.ValidationError: If the JSON does not conform to the expected schema.
        FileNotFoundError: If the config file or any required image assets do not exist.
    """
    config_dir = os.path.dirname(os.path.abspath(file_path))

    with open(file_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    jsonschema.validate(instance=config, schema=SCHEMA)

    # Dynamically resolve background music
    if config.get("background_music"):
        config["background_music"] = os.path.join(config_dir, config["background_music"])
        if not os.path.exists(config["background_music"]):
            raise FileNotFoundError(
                f"Configuration error: Background music asset not found at "
                f"'{config['background_music']}'."
            )

    # Asset validation check and dynamic path resolution
    for scene in config.get("scenes", []):
        if scene.get("image_path"):
            scene["image_path"] = os.path.join(config_dir, scene["image_path"])
            if not os.path.exists(scene["image_path"]):
                raise FileNotFoundError(
                    f"Configuration error: Source image asset not found at "
                    f"'{scene['image_path']}' for scene {scene.get('sequence')}."
                )

        # We only dynamically resolve the path, but do NOT enforce existence here,
        # as generate_all_voiceovers is responsible for synthesizing missing TTS audio downstream.
        if scene.get("voiceover_path"):
            scene["voiceover_path"] = os.path.join(config_dir, scene["voiceover_path"])

    return config
