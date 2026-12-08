# Pixel Factory

Internal bulk image-generation control plane for Project10dollar.

## Initial configuration
- Access: internal only (API key required)
- Generation priority: balanced
- Initial batch: 100 images
- GPU backend: ComfyUI on a RunPod Serverless worker
- Object storage: Cloudflare R2 (S3-compatible)
- API: FastAPI

## Architecture

Browser/dashboard -> FastAPI -> ComfyUI worker -> object storage.

The first milestone is an API-first MVP. It accepts a batch of prompts, submits each prompt to a ComfyUI-compatible worker, tracks job state, and stores generated files. Cloudflare Queues/D1 can be added as the durable distributed queue/database layer after the GPU endpoint and Cloudflare credentials are configured.

## Run locally

1. Copy `.env.example` to `.env` and set `PIXEL_FACTORY_API_KEY`.
2. Install dependencies: `pip install -r requirements.txt`.
3. Start the API: `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
4. Open `/docs` and authenticate using the configured API key in the `X-API-Key` header.

Without `COMFYUI_BASE_URL`, the service runs in dry-run mode and marks jobs as awaiting GPU configuration. It does not pretend images were generated.

## Batch API

`POST /api/batches`

```json
{
  "prompts": ["A cozy alpine village at Christmas"],
  "count_per_prompt": 1,
  "width": 1024,
  "height": 1024,
  "format": "png"
}
```

The service caps each request at 100 images by default. Change `MAX_BATCH_IMAGES` only after cost and capacity testing.

## Required secrets / configuration

See `.env.example`. Never commit API keys, RunPod tokens, Cloudflare credentials, or model weights.

## GPU workflow

Configure a ComfyUI-compatible API endpoint and a workflow JSON file. The workflow must expose prompt, width, height, seed, and save-image nodes; update node IDs in `app/comfyui.py` for the selected workflow. The RunPod worker endpoint must accept the ComfyUI API prompt payload or be wrapped by a small adapter.

## Security

This project is private-by-default in its intended use. Keep the GitHub repository private if it contains deployment configuration. Put the API behind a private access layer (for example Cloudflare Access) before exposing it beyond localhost. The API key is an additional application-level gate, not a substitute for network access controls.

## Status

Scaffold only: GPU credentials, ComfyUI workflow, Cloudflare R2 bucket, D1 database, and Queues are not provisioned by this repository commit.