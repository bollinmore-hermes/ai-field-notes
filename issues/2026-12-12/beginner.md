# Browser AI, Cryptography, Messaging and Firmware: What Counts as Success?

A model loads. A chart updates. A message is acknowledged. A firmware image builds. These are useful milestones—but each stops short of proving the outcome you actually want.

This follow-up moves from definitions to practical acceptance checks. The examples are **design walkthroughs, not newly executed experiments**. Research was collected on December 11, 2026; this English edition was prepared on December 12.

## 1. Browser AI: a working API is not a hardware-placement report

Our December 10 brief separated the browser API from the library that runs a model. Now imagine shipping a photo classifier.

**ONNX Runtime Web** loads the model. Its execution provider selects an interface such as WebGPU or WebNN. WebGPU exposes general GPU computation; WebNN focuses on neural-network operations and can target different device types. The WebNN guide documents CPU as the default preference, and describes unsupported operators falling back to WebAssembly. Selecting WebNN therefore does not prove that the whole model ran on an NPU, a specialized AI accelerator. [R01][R02]

Before promising acceleration, ask: does this browser expose the interface, does the runtime support the model's operations, and where did those operations actually execute? Then measure prediction correctness and the complete user-visible workflow. An API name is not a benchmark.

## 2. NPU and INT4: export settings are not device acceptance

The December 8 edition explained why four-bit weights do not automatically make an entire application four times smaller. The next checkpoint is deployment.

OpenVINO GenAI's README shows model preparation, an INT4 export example and a generation pipeline. That is a preparation path—not evidence that your exported model executes on a particular NPU. Separately, an NNCF README example demonstrates eight-bit post-training quantization. One example is not an exhaustive list of the tool's capabilities. [R03][R04]

Keep three records separate: **the weight format you exported, the runtime/device configuration you requested, and the device behavior you actually verified**. This pass did not establish INT4 compatibility for a specific NPU; treat that as an open acceptance gate, not a completed result.

## 3. System One: confidence needs the right question

Suppose an AI routes a support ticket to billing, technical support or a human. TypeSafe's System One documentation describes bounded decisions rather than open-ended writing. Its confidence documentation distinguishes the probability of a selected action from a broader measure of how concentrated the decision distribution is. These are not interchangeable safety certificates. [R09][R10]

The practical next step is to define when the system should abstain. Evaluate routing errors on examples representative of your service, then decide which cases require a human. A score that behaves well across a group is not a guarantee that one ticket is correct. We did not benchmark Jev or establish a universal acceptance threshold.

## 4. PostHog: logout is an identity boundary

Imagine two people using the same browser. Identifying a signed-in person can connect anonymous activity to that identity; the exact behavior must follow the SDK's identity rules. At logout, PostHog's reset guidance separates future activity from the previous identity. Without that boundary, a conversion chart can look plausible while attributing activity incorrectly. [R13][R14]

**Resetting identity is not the same operation as deleting historical data.** Privacy choices are another boundary: the saved documentation discusses collection and persisted opt-out state, not proof that every queued event is cancelled. Test the login/logout/second-user journey and your consent requirements separately. No live analytics integration was exercised here. [R12]

## 5. Cryptography: keep two migration checklists

The December 10 comparison distinguished X25519 key agreement, ML-KEM-768 key encapsulation and ML-DSA-87 signatures. Those names describe different jobs; replacing a signature does not replace session-key establishment. The earlier RFC and standards references remain background, not new measurements in this issue. [R18][R19][R20]

For a migration review, keep one checklist for **establishing the session secret** and another for **authenticating the peer or signed artifact**. NIST's dated selection and finalization announcements help explain why encryption/key-establishment work and digital signatures are separate tracks. They are not a current implementation compatibility matrix. [R05][R06]

The hybrid name X25519MLKEM768 belongs in the first discussion; it does not by itself tell you which authentication signature was used. This pass did not refresh its complete deployment requirements or perform a new TLS handshake. Do not reuse an old successful connection as proof that today's configuration is correct.

## 6. PE signatures: metadata is not a trust verdict

When examining a Windows executable, an **OID**—object identifier—names an algorithm or other defined item. Microsoft's signer-information structure contains algorithm identifiers and authenticated attributes; the algorithm-identifier structure also carries parameters. Finding these fields tells you what metadata is present, not whether the program should be trusted. [R07][R08]

A useful acceptance checklist separates parsing, checking the relevant signature and content, and applying the intended trust policy. This pass did not newly verify exact PE image-digest exclusions or all SignedData/signedAttrs encoding rules. Those details remain explicit gaps, not an implied Windows trust-validation success.

## 7. WebSocket and RabbitMQ: distinguish the acknowledgements

For a long-running browser request, a WebSocket can carry progress updates between browser and server. RabbitMQ is a message broker that can sit between a producer and a worker. These are different layers, not two interchangeable versions of the same tool. [R15][R16]

RabbitMQ distinguishes **publisher confirms**, which concern the publisher's interaction with the broker, from **consumer acknowledgements**, which can indicate successful receipt and processing of a delivery. A publisher confirm does not say that the worker finished the business operation. [R16]

Design the UI to distinguish “submitted,” “accepted by the broker” and “completed.” For a payment-like job, define which application event establishes completion and how a retry avoids repeating the business effect. These are design recommendations—not a claim of exactly-once processing or a deployed system.

## 8. coreboot and edk2: complementary responsibilities

coreboot's payload documentation separates initial hardware setup from the payload that takes over afterwards. It identifies edk2 as a development environment for UEFI and PI firmware applications. This makes the useful question **who performs each boot-stage responsibility**, rather than simply asking which project wins. [R17]

Map your board's initialization path, the intended payload and the interfaces it must provide. A successful build does not establish board compatibility, a valid trust configuration or a safe flashing procedure. This research did not build or flash firmware, and it does not recommend flashing an unvalidated image.

## The takeaway

For every success message, finish this sentence: **“This proves ___, but it does not yet prove ___.”** That small habit makes model deployment, analytics, cryptographic migration, messaging and firmware reviews much more precise.

For source qualifications, rejected interpretations and unresolved coverage, open the optional advanced page. No new model benchmark, NPU run, TLS experiment, analytics deployment, messaging deployment or firmware operation was performed for this issue.
