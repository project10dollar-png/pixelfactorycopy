# ComfyUI workflow

Export a workflow from ComfyUI using **Save (API Format)** and save it here as `text_to_image_api.json`.

The starter adapter expects:
- node `6`: positive CLIP text encode node, input `text`
- node `5`: Empty Latent Image node, inputs `width`, `height`, `batch_size`
- an output node that writes an image and appears in the prompt history outputs

Node IDs vary by workflow. Edit `app/comfyui.py` to match your exported workflow. Do not commit model weights or credentials.
