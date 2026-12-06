#!/bin/sh
# Download NVIDIA BFCL-Hi (CC-BY-4.0) raw JSON files. Do not use datasets.load_dataset (see the dataset's EVAL.md).
set -e
mkdir -p data/bfcl_hi/possible_answer && cd data/bfcl_hi
for c in irrelevance multiple parallel parallel_multiple relevance simple; do
  curl -sfL -o BFCL_v2_live_$c.json https://huggingface.co/datasets/nvidia/BFCL-Hi/resolve/main/BFCL_v2_live_$c.json
done
for c in multiple parallel parallel_multiple simple; do
  curl -sfL -o possible_answer/BFCL_v2_live_$c.json https://huggingface.co/datasets/nvidia/BFCL-Hi/resolve/main/possible_answer/BFCL_v2_live_$c.json
done
