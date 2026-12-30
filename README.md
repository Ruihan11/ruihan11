# Hi there, Bye there

<!-- PR_HISTORY:START -->
### Open Source PRs

**[fla-org/flash-linear-attention](https://github.com/fla-org/flash-linear-attention)** (9)
- `2026-12-29` [#2320](https://github.com/fla-org/flash-linear-attention/pull/2320) [Fix] Avoid the invalid SM80 GDN WY backward configuration
- `2026-12-29` [#2378](https://github.com/fla-org/flash-linear-attention/pull/2378) [Perf] Fuse forward state updates and output projection for selected GDN-2 shapes
- `2026-12-18` [#2200](https://github.com/fla-org/flash-linear-attention/pull/2200) [Perf] Reduce GDN backward peak memory
- `2026-12-15` [#2139](https://github.com/fla-org/flash-linear-attention/pull/2139) [Perf] Fuse the KDA state update and output projection in CP
- `2026-12-08` [#2030](https://github.com/fla-org/flash-linear-attention/pull/2030) [Perf] Select the Wall decode anchor directly for a single token
- ... [view all 9 PRs →](https://github.com/fla-org/flash-linear-attention/pulls?q=is%3Apr+is%3Amerged+author%3ARuihan11)

**[modelscope/ms-swift](https://github.com/modelscope/ms-swift)** (6)
- `2026-12-30` [#10971](https://github.com/modelscope/ms-swift/pull/10971) perf(sequence-parallel): vectorize packed ring attention padding and half-index
- `2026-09-09` [#10064](https://github.com/modelscope/ms-swift/pull/10064) perf(cuda): vectorize ring attention LSE extractio
- `2026-09-07` [#10021](https://github.com/modelscope/ms-swift/pull/10021) perf(rlhf): vectorize padding-free log-probability restore
- `2026-09-07` [#10002](https://github.com/modelscope/ms-swift/pull/10002) perf(npu): vectorize ring attention LSE extractio
- `2026-08-24` [#9958](https://github.com/modelscope/ms-swift/pull/9958) perf(rlhf): vectorize padding-free sequence reductions
- ... [view all 6 PRs →](https://github.com/modelscope/ms-swift/pulls?q=is%3Apr+is%3Amerged+author%3ARuihan11)

**[tile-ai/TileOPs](https://github.com/tile-ai/TileOPs)** (7)
- `2026-08-25` [#1982](https://github.com/tile-ai/TileOPs/pull/1982) [Perf][FFT] Reuse twiddle LUT in complex128 SMEM stages
- `2026-08-11` [#1884](https://github.com/tile-ai/TileOPs/pull/1884) [Perf][FFT] Fuse complex packing into the final butterfly and read twiddles from the LUT
- `2026-08-04` [#1831](https://github.com/tile-ai/TileOPs/pull/1831) [Perf][FusedTopK] fuse renormalize into kernel
- `2026-07-15` [#1707](https://github.com/tile-ai/TileOPs/pull/1707) [Perf][FP8_LIGHTING_INDEXER] add kv_group==1 fast path with direct GEMM accumulation
- `2026-07-13` [#1691](https://github.com/tile-ai/TileOPs/pull/1691) [Perf][FP8_LIGHTING_INDEXER] drop logits clone and bound clean_logits scan
- ... [view all 7 PRs →](https://github.com/tile-ai/TileOPs/pulls?q=is%3Apr+is%3Amerged+author%3ARuihan11)

**[tile-ai/tilelang](https://github.com/tile-ai/tilelang)** (1)
- `2026-08-11` [#2894](https://github.com/tile-ai/tilelang/pull/2894) [BugFix][CUDA] Provide htan overloads for fp16/bf16 tangent
<!-- PR_HISTORY:END -->
