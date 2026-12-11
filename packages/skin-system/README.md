# Skin system

A small, dependency-free TypeScript core for non-destructive, mask-weighted skin stylization.

## Current capability

- Applies tonal quantization, saturation and contrast to RGBA pixel buffers.
- Uses grayscale mask values as per-pixel blend weights; black preserves the original and white applies the full effect.
- Preserves the original alpha channel and never mutates input buffers.
- Browser UI supplies an optional pre-smoothed pixel source; the core remains independent of Canvas and React.

## Limits

This is a deterministic image stylizer, not albedo recovery, AI texture generation, anatomical segmentation, UV seam repair, or a 3D material pipeline. Outputs require visual and license review.
