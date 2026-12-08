import asyncio, json, uuid
from pathlib import Path
import httpx
from .config import get_settings
from .storage import save_output

class ComfyUIError(RuntimeError):
    pass

async def generate_image(prompt: str, width: int, height: int, image_format: str) -> str:
    settings = get_settings()
    if not settings.comfyui_base_url:
        raise ComfyUIError("GPU backend is not configured. Set COMFYUI_BASE_URL and upload a compatible workflow.")
    workflow_path = Path(settings.comfyui_workflow_path)
    if not workflow_path.exists():
        raise ComfyUIError(f"Workflow file not found: {workflow_path}")
    workflow = json.loads(workflow_path.read_text())
    # Replace these node IDs/inputs to match the selected ComfyUI API workflow.
    # Node 6: CLIPTextEncode positive prompt; Node 5: EmptyLatentImage dimensions.
    if "6" in workflow:
        workflow["6"].setdefault("inputs", {})["text"] = prompt
    if "5" in workflow:
        workflow["5"].setdefault("inputs", {}).update({"width": width, "height": height, "batch_size": 1})
    client_id = str(uuid.uuid4())
    base = settings.comfyui_base_url.rstrip("/")
    async with httpx.AsyncClient(timeout=settings.comfyui_timeout_seconds) as client:
        response = await client.post(f"{base}/prompt", json={"prompt": workflow, "client_id": client_id})
        response.raise_for_status()
        prompt_id = response.json().get("prompt_id")
        if not prompt_id:
            raise ComfyUIError("ComfyUI did not return a prompt_id.")
        deadline = asyncio.get_running_loop().time() + settings.comfyui_timeout_seconds
        history = {}
        while asyncio.get_running_loop().time() < deadline:
            await asyncio.sleep(settings.comfyui_poll_seconds)
            check = await client.get(f"{base}/history/{prompt_id}")
            check.raise_for_status()
            history = check.json().get(prompt_id, {})
            outputs = history.get("outputs", {})
            for node in outputs.values():
                for item in node.get("images", []):
                    file_response = await client.get(f"{base}/view", params={
                        "filename": item["filename"],
                        "subfolder": item.get("subfolder", ""),
                        "type": item.get("type", "output"),
                    })
                    file_response.raise_for_status()
                    return save_output(file_response.content, image_format)
        raise ComfyUIError("Timed out waiting for ComfyUI output.")
