import re
from .constants import get_category, get_name
from nodes import LoraLoader
import folder_paths

class RgthreeLoraLoaderStack:
  """A Lora Loader that can stack up to 4 loras."""

  NAME = get_name('Lora Loader Stack')
  CATEGORY = get_category()

  @classmethod
  def INPUT_TYPES(cls):  # pylint: disable = invalid-name, missing-function-docstring
    return {
      "required": {
        "model": ("MODEL",),
        "clip": ("CLIP",),
        "lora_count": ("INT", {
          "default": 4,
          "min": 0,
          "max": 64,
          "step": 1,
          "orig_default": 4,
          "orig_min": 1,
          "orig_max": 64
        }),
      },
      "optional": {
        "loras": ("LORA_STACK",),
      },
      "hidden": {
        "lora_details": "LORA_DETAILS",
      },
    }

  RETURN_TYPES = ("MODEL", "CLIP", "LORA_STACK")
  RETURN_NAMES = ("MODEL", "CLIP", "LORA_STACK")
  FUNCTION = "load_lora"

  def load_lora(self, model, clip, lora_count=4, loras=None, **kwargs):
    """Loads and stacks loras."""
    lora_details = []
    if loras is not None:
      lora_details.extend(loras)

    # `lora_details` is a list of tuples, where each tuple is (lora_name, lora_model_strength, lora_clip_strength)
    # kwargs are all the widgets when the node is executed.
    # We will start with a matched set of details and whittle it down.
    loras_left_to_process = list(lora_details)
    loras_to_add = []

    # Collect all lora inputs
    input_loras = {}
    for key, value in kwargs.items():
      if key.startswith('lora_'):
        index = int(key.split('_')[1])
        if index not in input_loras:
          input_loras[index] = {}
        input_loras[index]['lora'] = value
      elif key.startswith('strength_model_'):
        index = int(key.split('_')[2])
        if index not in input_loras:
          input_loras[index] = {}
        input_loras[index]['strength_model'] = value
      elif key.startswith('strength_clip_'):
        index = int(key.split('_')[2])
        if index not in input_loras:
          input_loras[index] = {}
        input_loras[index]['strength_clip'] = value

    # Process them
    for index in sorted(input_loras.keys()):
      lora_name = input_loras[index].get('lora', 'None')
      if lora_name is None or lora_name == 'None':
        continue

      strength_model = input_loras[index].get('strength_model', 1.0)
      strength_clip = input_loras[index].get('strength_clip', 1.0)

      # Check if we have a matching lora in the stack
      found = False
      for i, lora_detail in enumerate(loras_left_to_process):
        if lora_detail[0] == lora_name:
          loras_left_to_process.pop(i)
          if strength_model != 0:
            model, clip = LoraLoader().load_lora(model,
                                                 clip,
                                                 lora_name,
                                                 lora_detail[1] * strength_model,
                                                 lora_detail[2] * strength_clip)
          found = True
          break
      if not found:
        loras_to_add.append((lora_name, strength_model, strength_clip))

    # Add new loras
    for lora_name, strength_model, strength_clip in loras_to_add:
      if strength_model != 0:
        model, clip = LoraLoader().load_lora(model, clip, lora_name, strength_model,
                                             strength_clip)
      lora_details.append((lora_name, strength_model, strength_clip))

    return (model, clip, lora_details)