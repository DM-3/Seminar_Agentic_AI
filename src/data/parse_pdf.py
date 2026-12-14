import json
import gc
from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling_core.types.doc import DoclingDocument
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    granite_picture_description,
    smolvlm_picture_description
)
from docling.document_converter import (
    DocumentConverter, 
    PdfFormatOption,
)
from docling.datamodel.accelerator_options import (
    AcceleratorDevice,
    AcceleratorOptions,
)



SRC = "https://ww1.microchip.com/downloads/en/DeviceDoc/Atmel-7810-Automotive-Microcontrollers-ATmega328P_Datasheet.pdf"
DST = "data/ATmega328P_Datasheet"

total_pages = 294
chunk_size = 50
json_files = []



# --- 1. Configure the converter pipeline ---

pipeline_options = PdfPipelineOptions(
    accelerator_options=AcceleratorOptions(
        device=AcceleratorDevice.CUDA,
    )
)

# Enable picture description using the VLM engine
pipeline_options.do_picture_description = True
pipeline_options.picture_description_options = smolvlm_picture_description  # granite_picture_description
pipeline_options.picture_description_options.prompt = (
    "Describe this image in as few sentences as necessary. Be concise and accurate."
)
# Crop and embed picture images so the VLM can actually see them
pipeline_options.generate_picture_images = True
pipeline_options.images_scale = 1.0

# Disable storing intermediate parsed pages to cut RAM usage
pipeline_options.generate_parsed_pages = False

converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)



# --- 2. Convert in chunks and save each to disk ---

for start in range(1, total_pages + 1, chunk_size):
    end = min(start + chunk_size - 1, total_pages)
    result = converter.convert(source=SRC, page_range=(start, end))
    
    chunk_file = Path(f"chunk_{start}_{end}.json")
    result.document.save_as_json(chunk_file)
    json_files.append(chunk_file)
    
    # Explicitly unload backend buffers and force garbage collection
    if hasattr(result.input, "_backend") and result.input._backend:
        result.input._backend.unload()
    del result
    gc.collect()



# --- 3. Recombine chunks in order and export ---

docs = [DoclingDocument.load_from_json(f) for f in json_files]
full_doc = DoclingDocument.concatenate(docs)

full_doc.save_as_markdown(f"{DST}.md")
full_doc.save_as_json(f"{DST}.json")
