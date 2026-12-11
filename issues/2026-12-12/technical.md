# Browser AI, Cryptography, Messaging and Firmware: Evidence and Open Gates

## Scope and provenance

This edition reuses the bounded local investigation collected December 11, 2026 and the completed semantic review. Report preparation and publication are a separate December 12 delivery continuation. The investigator was Qwen3.5 9B, mlx-community, four-bit MLX, exposed through the local route alias overnight-investigator. Main performed semantic editorial review and English writing. No cloud investigation replaced missing local sources.

Eight usable handoffs resulted from fourteen preserved attempts, including six unsuccessful first passes. These are not fourteen independent accepted studies. Source reads across retries are not independent experiments. Source excerpts and mutable repository branches limit completeness; hashes identify the captured source responses, not a permanent upstream version.

## Topic coverage and continuity

- WebGPU versus WebNN, WebNN and ONNX Runtime: extends December 10 and the classifier validation with operator fallback and placement acceptance. The IO-binding requirement for a pre-created MLContext is conditional, not required for every use of WebNN. [R01][R02]
- NPU plus INT4 symmetric quantization and OpenVINO GenAI: extends December 8 with model-preparation versus device-acceptance boundaries. The eight-bit PTQ example cannot establish absence of INT4 support. No NPU-specific INT4 mode or symmetric-weight support was accepted as verified. [R03][R04]
- System One model: relates bounded action choice to abstention. Generic confidence concentration and selected-action probability are not interchangeable. Vendor model listings are not independent benchmark results; unsupported training-algorithm detail was removed. [R09][R10][R11]
- PostHog: follows the shared-browser identity boundary. Historical deletion, identity reset and consent are distinct concerns. A statement about persisted opt-out state does not establish cancellation of already-queued events. [R12][R13][R14]
- X25519, x25519mlkem768, and ML-KEM-768 versus ML-DSA-87: two migration checklists, not another algorithm-size table. The 2022 announcement is a selection announcement, not a draft standard. The 2024 announcement is dated background; parameter-set details rely on previously published references. Fresh hybrid implementation coverage remains incomplete. [R05][R06][R18][R19][R20]
- PE image digest, SignedData digest, OID and signedAttrs: new material is limited to signer metadata and algorithm identifiers. Do not generalize an algorithm-identifier description to private-key encryption only: the signer structure uses identifiers for hashing too. Exact PE hashing exclusions, canonical signedAttrs encoding and full trust validation remain unresolved in this pass. [R07][R08]
- WebSocket and RabbitMQ: separates transport from broker responsibilities and publisher confirms from consumer processing acknowledgements. Reject the blanket interpretation that all acknowledgements are transport-only; reject any automatic exactly-once business guarantee. The standard WebSocket API's buffering/backpressure caveat is another implementation concern, not a broker durability promise. [R15][R16]
- coreboot and edk2: describes initialization/payload roles from the coreboot payload page. No blanket SELF-format claim was accepted. No particular board, UEFI/PI implementation, trust policy or flashing procedure was validated. [R17]

## What is not a result

No application classifier, complete ONNX/OpenVINO pipeline, NPU execution, Jev evaluation, cryptographic vector test, new TLS handshake, PostHog deployment, RabbitMQ deployment, Windows trust verification or firmware flash was executed for this edition. The local investigator's successful text inference is not any of those application tests. Historical experiments remain historical; they were not rerun or counted as new.

OpenVINO documentation retrieval encountered TLS-verification failures. A bounded follow-up used official project GitHub material without disabling certificate verification. Some other first passes encountered unavailable sources or exhausted tool calls before finishing; their failures were preserved rather than relabeled as accepted studies.

## How to read the evidence

The beginner page deliberately gives practical acceptance questions rather than unsupported compatibility recommendations. A reference may support a narrower statement than its surrounding topic. Neither source counts nor website tests prove scientific completeness. Follow a source for context, and use the recorded limitations when deciding whether a fresh implementation-specific validation is needed.

## Earlier coverage

- December 10: browser execution layers and cryptographic responsibilities.
- December 8: NPU, INT4 representation and actual versus requested hardware execution.
- December 7: System One, hybrid connections, PostHog and Authenticode.

The public package contains article sources, a source-metadata index and this evidence boundary only. Private source caches, control records, allowance observations, authorization records and investigator receipts are not public attachments.
