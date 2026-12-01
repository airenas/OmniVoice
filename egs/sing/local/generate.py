import argparse
import json
import logging
import os
import sys
import time

import numpy as np
import soundfile as sf
import torch
from tqdm import tqdm

from omnivoice import OmniVoice


def tts(model, text, language: str = "lt", num_step: int = 32, guidance: float = 4.0):
    started = time.perf_counter()
    with torch.inference_mode():
        audio = model.generate(
            text=text,
            language=language,
            num_step=num_step,
            guidance_scale=guidance,
            class_temperature=0.0,
            position_temperature=5.0,
        )[0]
    generation_seconds = time.perf_counter() - started
    audio_duration = len(audio) / model.sampling_rate
    logging.info(f'  Duration: {audio_duration:.2f}s')
    logging.info(f'  In: {generation_seconds:.2f}s')
    logging.info(f'  RTF: {generation_seconds / audio_duration:.2f}x')
    return np.asarray(audio, np.float32)


def main(argv):
    parser = argparse.ArgumentParser(
        description="Generate audio for a given text using OmniVoice model",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--input",
        default="-",
        help="Input text file. Sentence per line",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Output directory to write JSONL files",
    )
    parser.add_argument(
        "--model",
        default=".",
        help="Path to Omnivoice model checkpoint",
    )
    args = parser.parse_args(argv)

    logging.info(f"Input file: {args.input}")
    logging.info(f"Output directory: {args.output_dir}")
    logging.info(f"Loading model from: {args.model}")

    device = "cuda"

    num_step = 32
    guidance = 4.0

    logging.info(f"num steps {num_step}")
    logging.info(f"guidance {guidance}")

    model = OmniVoice.from_pretrained(
        args.model,
        device_map=device,
        dtype=torch.float16,
    )

    out_dir = args.output_dir
    os.makedirs(out_dir, exist_ok=True)

    with open(args.input, "r", encoding="utf-8") as fr:
        for i, line in enumerate(tqdm(fr, desc="reading file")):
            # {"id": "NER_KLA_0004_008", "audio_path": "./corpus/final/wavs/NER_KLA_0004_008.wav", "text": "sil f\"e! sil", "language_id": "lt"}
            l = line.strip()
            if not l:
                continue
            data = json.loads(l)
            id = data["id"]
            text = data["text"]
            lang = data.get("language_id", "lt")
            logging.info(f"Generating audio for line {i}: {id}, {text}")
            wav = tts(model, text, language=lang, num_step=num_step, guidance=guidance)

            filename = os.path.join(out_dir, f"output_{i}.wav")
            sf.write(filename, wav, model.sampling_rate)


if __name__ == "__main__":
    formatter = "%(asctime)s %(levelname)s [%(filename)s:%(lineno)d] %(message)s"
    logging.basicConfig(format=formatter, level=logging.INFO)
    logging.info(f"Starting")
    main(sys.argv[1:])
    logging.info(f"Done")
