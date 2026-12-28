# WebNN Deployment: Evidence Boundaries and Fallback Semantics

Research date: 2026-12-28

## Accepted evidence

The single accepted source is the retrieved ONNX Runtime Web guide, “Using WebNN.” Its quotation context describes WebNN as an interface that can use CPUs, GPUs or NPUs; it describes availability in recent Chrome and Edge releases on listed platforms behind a browser flag. These are attributed documentation statements, not an independently verified browser support survey. [R01]

The guide recommends considering the WebNN execution provider when it supports most model operators, with unsupported operators falling back to the WASM execution provider. This supports discussing operator-level fallback in that setting. It does not establish that an arbitrary model, configuration or unavailable API will recover successfully. [R01]

## Corrections applied before reporting

- Removed the investigator's “only” qualification about browser availability: the quoted statement does not establish exclusivity.
- Kept the browser flag statement attributed to the guide rather than claiming a live compatibility test.
- Distinguished operator fallback from absent-API and initialization-failure handling. The report's release policy is a proposed application design, not a documented automatic behavior.
- Did not convert the guide's performance and efficiency motivations into measured benefits.
- Did not infer actual device placement, full-model NPU execution or support for a particular model from provider selection.

## The deployment contribution

Earlier coverage already distinguished execution-provider choice from device execution and mentioned WASM fallback. This installment adds a conditional-release decision: do not promise universal feature continuity until the unavailable-WebNN route has been independently validated. The proposed acceptance questions separate interface exposure, model/provider compatibility and actual execution evidence. This is reasoning from the accepted documentation, not additional source discovery or an implementation tutorial.

No application or hardware experiments were executed.

## Unresolved technical details

The evidence does not establish an operator-by-operator compatibility table, the complete fallback mechanism, exact session options, error-handling behavior, or correctness for a specific model. It does not identify a reliable method for physical-device attribution. No current browser build matrix, timing measurement, power measurement or comparison with another provider was collected. A complete runnable deployment recipe would require those missing implementation details and validation; this supplement does not supply invented ones.

## Method boundary

The existing local investigation supplied a compact packet with two claims and one retrieved official source. Its receipt records three searches and one page read, despite the commission's requested maximum of two narrow searches. That deviation is preserved, not retroactively treated as compliant. No additional investigation, source replay or experiments were performed during editorial review. Acceptance here concerns the qualified source semantics and the clearly labeled deployment proposal; it does not certify compliance with the earlier search-count instruction.
