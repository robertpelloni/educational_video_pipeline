# DEPLOYMENT INSTRUCTIONS

## Local Environment Setup

1. **Python Installation:** Ensure Python 3.12+ is installed.
2. **System Dependencies:** `ffmpeg` binaries must be installed on your system PATH as it is required by the `ffmpeg` rendering engine (`src/ffmpeg_engine.py`; `moviepy` is retired).
3. **Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## API Credentials & Configuration

### YouTube Data API v3
To enable the headless publisher module, you must provide Google OAuth 2.0 credentials.

1. Navigate to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project or select an existing one.
3. Enable the **YouTube Data API v3**.
4. Navigate to **Credentials** -> **Create Credentials** -> **OAuth client ID**.
5. Configure the OAuth consent screen if prompted (set it to 'Testing' or 'External' depending on your org rules).
6. Download the resulting JSON credentials file.
7. Rename the file to `client_secrets.json` and place it in the root directory of this repository.

*Note: On the first run of the pipeline, a browser window will open to authorize the app. A `token.json` file will be generated locally to maintain session state for subsequent headless runs.*

## Local Execution (Docker)
No `docker-compose.yml` is checked in, so there is no compose stack to
bring up. For local runs use either the service script or a plain
`docker build`:
```bash
./start_services.sh
```
This starts the project Redis on port 6380 (`CELERY_BROKER_URL`), the
FastAPI backend (port 8000), and a Celery worker. Alternatively, build
the single-service image defined by `Dockerfile` (Python 3.12-slim +
ffmpeg, entrypoint `python main.py`):
```bash
docker build -t video-pipeline:latest .
```

## Kubernetes Deployment
To deploy the pipeline to a Kubernetes cluster for large-scale batch processing:

1. **Create the credentials secret:**
   ```bash
   kubectl create secret generic api-credentials \
     --from-literal=username=your_admin_user \
     --from-literal=password=your_secure_password
   ```

2. **Apply the deployment manifests:**
   ```bash
   kubectl apply -f k8s/redis-deployment.yaml
   kubectl apply -f k8s/api-deployment.yaml
   kubectl apply -f k8s/worker-deployment.yaml
   kubectl apply -f k8s/ingress.yaml
   ```

3. **Verify running pods:**
   ```bash
   kubectl get pods
   ```

The FastAPI application will be accessible based on the Ingress controller configuration. You can trigger the video pipeline by sending a POST request to the `/generate` endpoint on the API server.