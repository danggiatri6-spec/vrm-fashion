# Skin system

A dependency-free TypeScript core for non-destructive skin texture processing.

## Mask-weighted stylization

- Applies tonal quantization, saturation and contrast to RGBA pixel buffers.
- Uses grayscale mask values as per-pixel blend weights; black preserves the original and white applies the full effect.
- Preserves the original alpha channel and never mutates input buffers.
- Browser UI supplies an optional pre-smoothed pixel source; the core remains independent of Canvas and React.

## Non-destructive overlay stack

`overlay-stack.ts` defines a versioned stack contract for independent makeup, freckles, tattoo, scar, detail and custom layers. It validates stable IDs, safe relative paths, SHA-256 declarations, mask provenance, opacity, blend mode, unique ordering, explicit license rights and review state. It returns layers sorted by order and an effective list containing only enabled, non-transparent layers.

## RGBA compositor

`compositor.ts` composites straight-alpha RGBA buffers with normal, multiply, screen and add blend modes. Optional opaque grayscale masks provide per-pixel coverage; layer opacity and source alpha are multiplied with mask coverage. Layers are applied in the order supplied, and helpers are provided to sort manifest layers by order. All functions return fresh buffers and never mutate BaseColor or layer inputs.

The compositor expects pixel buffers already decoded and resampled to the exact BaseColor dimensions. It does not load image files, verify hashes/dimensions against file bytes, infer UV semantics, project overlays onto a mesh, or validate anatomical placement. Color math currently operates directly on 8-bit sRGB channel values (not linear-light compositing); a color-managed linear workflow remains future work.

## Limits

This is not albedo recovery, AI texture generation, anatomical segmentation, UV seam repair, or a production 3D material pipeline. Generated and imported layers require visual and license review.
