# Weekly Research: Local AI, Digital Trust, Identity and Reliable Systems

**December 7–13, 2026 · Asia/Taipei · Prepared December 13**

This report consolidates five published editions from Main's research archive. Repeated topics are merged into a progression rather than counted as separate discoveries. The December 7 edition was researched on December 6; the December 13 edition was researched on December 12 and released in advance. This is a synthesis of existing evidence, not a new investigation or a fresh compatibility survey.

## Executive summary

The week's most useful result was a clearer way to judge technical success:

- **A model format is not an execution guarantee.** INT4, a selected provider and a successful session do not prove NPU placement or better application performance.
- **A confidence score is not permission to act.** Bounded AI decisions still need task-specific evaluation, abstention and safeguards.
- **Establishing a secret is not authenticating a peer.** Key agreement, key encapsulation, signatures and trust policies have different responsibilities.
- **Login is not API authorization.** Token decoding, validation, permissions, background-job completion and logout are separate gates.
- **An acknowledgement or successful build proves only a limited milestone.** Neither automatically establishes a completed business operation or safe firmware deployment.

## 1. How the research progressed

- **December 7 edition:** System One/Jev decision-making, confidence interpretation, hybrid TLS, PostHog identity, MLX/LoRA configuration and Authenticode rules. Preparation occurred December 6. [W1]
- **December 8 edition:** NPU and INT4 symmetric quantization, packing and scale overhead, and a narrow WebGPU experiment. This supplied concrete evidence that four-bit storage can coexist with floating-point GPU computation without proving NPU execution. [W2]
- **December 10 edition:** separated WebGPU/WebNN APIs, ONNX Runtime providers and OpenVINO GenAI pipelines; clarified X25519, ML-KEM and ML-DSA. This was source review and environment inventory, not new inference or cryptographic execution. [W3]
- **December 12 edition:** extended the work into practical acceptance boundaries, adding WebSocket/RabbitMQ and coreboot/edk2 while revisiting AI, cryptography and analytics. [W4]
- **December 13 edition:** connected SSO, OAuth, OpenID Connect, JWT, PKCE, API permission checks and logout. It was prepared December 12 and published ahead of its edition date. [W5]

## 2. Local and browser AI: trace the complete execution path

The research moved from “can this model use an accelerator?” to a more useful chain: **model representation → runtime → execution interface/provider → actual hardware → application result**.

WebGPU exposes programmable GPU computation. WebNN is neural-network-focused and is not an NPU-only switch. ONNX Runtime executes models through providers; OpenVINO GenAI adds higher-level generation workflow responsibilities. These are related layers, not interchangeable product names. A Python provider inventory also cannot establish browser capabilities. [W2][W3]

INT4 describes numerical representation, not device placement. Symmetric scaling, grouping, zero-point conventions, packing and metadata must match the consuming runtime. Smaller groups can reduce error on some data while increasing scale-storage overhead. Lower weight error does not automatically imply better task output. [W2]

The concrete experiment was deliberately narrow: **20 numerical/format tests passed**, and **three custom WebGPU cases produced 96 outputs within predefined tolerance**. It unpacked four-bit data and performed floating-point computation on an Apple/Metal GPU. It did not run WebNN, establish native NPU execution, benchmark a language model or measure power savings. Re-running the same fixtures is not another independent study. [W2]

Later work added deployment checks: operator coverage, fallback, input/output copies and the distinction between requested device preference and observed placement. The classifier example remained conceptual. [W4]

**Practical implication:** define correctness and user-visible latency requirements first; then verify the actual model/device path rather than treating an export setting as acceptance.

## 3. AI decisions and MLX/LoRA: evaluate the outcome, not the wrapper

System One/Jev was investigated as a bounded-decision component: choose among predefined actions rather than generate unrestricted prose. The important correction was that a distribution-concentration confidence measure is not automatically the probability that a particular decision is correct. A threshold cannot simply be transferred across action spaces or risk levels. No independent Jev accuracy benchmark was completed. [W1][W4]

For MLX/LoRA, a source-level configuration check showed why names such as alpha and scale must be interpreted in the specific implementation and version. The reported isolated-function probe was not actual adapter training. The larger lesson was to preserve a base-model comparison and a separate evaluation set; a completed training run or falling training loss is not proof of useful improvement. [W1]

**Practical implication:** distinguish decision-quality evaluation, parameter-wiring checks and actual training outcomes. High confidence should not authorize refunds, deletion or other consequential actions on its own.

## 4. Cryptography and executable signatures: separate the jobs and trust layers

The cryptography work clarified three different roles: X25519 key agreement, ML-KEM-768 key encapsulation and ML-DSA-87 digital signatures. ML-KEM and ML-DSA do not replace one another, and their parameter-name numbers are not directly comparable security-bit counts. [W3]

The December 7 edition reported one successful hybrid TLS connection using X25519MLKEM768, with hostname and certificate verification. It was a narrow observation involving one tool, endpoint and network path, prepared before this reporting week. Authentication in that recorded handshake still used ECDSA; the result did not establish an entirely post-quantum authentication chain or universal browser, VPN or firmware compatibility. It was not rerun for this weekly report. [W1]

PE/Authenticode work likewise separated file-content protection, CMS/SignedData attributes, algorithm identifiers and parameters, object identifiers (OIDs), encoding and certificate trust. Different content can produce different digest values without permitting arbitrary algorithm combinations. Constructed rejection cases helped exercise selected attribute/encoding rules, not a complete Windows or UEFI trust verifier. Later metadata-focused work did not close all exact PE-hashing or signedAttrs questions. [W1][W4]

**Practical implication:** maintain separate acceptance checks for secret establishment, peer authentication, signature/content correctness and the intended trust policy.

## 5. Identity, analytics and authorization: follow the person and the permission

PostHog coverage showed that a plausible conversion count can still identify the wrong people. The synthetic example was an illustration of attribution failure, not a deployed-product fault test. Anonymous-to-identified linking, unique identifiers and reset-on-logout need their own checks. Identity reset is not historical-data deletion, consent compliance or token revocation. [W1][W4]

The final edition extended that boundary into authentication:

- SSO describes a shared sign-in experience/session pattern.
- OAuth concerns delegated access; OpenID Connect adds an authentication layer.
- JWT is a representation, not a login protocol or permission policy; not every access token should be decoded as JWT.
- PKCE binds authorization-code redemption to a verifier in the documented flow; it does not replace TLS or API authorization.
- APIs must apply the intended token contract, including trusted issuer/signing keys, lifetime, audience and permissions. Decoding JSON is not verification.

A security-sensitive editorial correction was to reject copying an intermediate SDK example with audience validation disabled as a complete validator: the source explicitly deferred additional audience checks. Likewise, an organization-server issuer example was not accepted as a universal custom-API default. Logout was treated as several session boundaries, not automatic revocation of every token or cancellation of every accepted job. No real login service or token-validation integration was executed. [W5]

**Practical implication:** test sign-in, API authorization, analytics attribution and logout effects independently; one successful screen cannot certify all of them.

## 6. Messaging and firmware: know which stage finished

WebSocket and RabbitMQ were compared as different layers: a browser/server communication channel versus a message broker. RabbitMQ publisher confirms concern the publisher/broker interaction; consumer acknowledgements can indicate successful receipt and processing of a delivery. A publisher confirm does not prove the worker completed the business operation. Exactly-once business effects require application-specific design and were not demonstrated. [W4]

The firmware work distinguished coreboot's initialization/payload boundary from edk2's UEFI/PI development role. This was a responsibilities comparison, not a board-support certification, successful firmware build or safe-flashing demonstration. No image was flashed. [W4]

**Practical implication:** name the precise completion state—accepted request, processed delivery, committed business effect, initialized hardware or validated payload—and specify the next acceptance gate.

## 7. Evidence status: what is established and what remains open

**Existing narrow results:** the published hybrid TLS observation; isolated formula/configuration and constructed signature-rule probes; the INT4 numerical tests and custom WebGPU computation. These retain their original dates, environments and limitations. [W1][W2]

**Documented or conceptual, not deployed:** the classifier, later runtime comparisons, authentication journey, analytics boundaries, asynchronous-job design and firmware-role comparison. Source statements, examples and successful report publication are not application-validation results. [W3][W4][W5]

**Still open:** real-model NPU placement and end-to-end performance; compressed-model task quality; Jev calibration/accuracy; actual MLX fine-tuning; deployed analytics/authentication/messaging behavior; complete Windows/UEFI trust verification and board-specific firmware compatibility.

Later local source investigation used Qwen3.5 9B, four-bit MLX, with Main performing semantic editorial review. That provenance is confirmed for the later local runs, not retroactively asserted for every older study. This weekly synthesis performed no new investigation, application experiment or external-source refresh. [W4][W5]

## 8. Questions worth taking into the next research cycle

These are proposed follow-ups, not newly authorized tasks:

1. For one chosen model/device combination, what evidence would jointly establish acceptable output, actual operator placement and end-to-end performance?
2. For one authentication/API workflow, how would invalid issuer, audience, lifetime and permissions be rejected, and what should logout change for in-flight work?
3. For a signed artifact or boot path, which exact platform trust and compatibility checks are still missing beyond parsing, signature mathematics or a successful build?

The unifying habit is simple: **“This proves ___, but it does not yet prove ___.”** The week's progress was learning to fill those blanks precisely.

## Source index

W1 — December 7 published edition: System One, hybrid connections, PostHog, MLX/LoRA and digital signatures. Researched December 6.

W2 — December 8 published edition: NPU, INT4 symmetric quantization and WebNN. Researched December 7.

W3 — December 10 published edition: browser/native runtime layers and cryptographic roles. Researched December 9.

W4 — December 12 published edition: practical acceptance boundaries, messaging and firmware. Researched December 11.

W5 — December 13 published edition: SSO, OAuth, OpenID Connect and JWT. Researched/prepared December 12 and released in advance.


The public source index provides article URLs, edition dates and captured-input SHA-256 hashes. Original reports retain their primary-source bibliographies and detailed limitations. Coverage is Main's verifiable archive, not other profiles or every researcher outside this archive.
