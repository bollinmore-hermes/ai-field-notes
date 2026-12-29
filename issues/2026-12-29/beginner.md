# coreboot and edk2: A Successful Build Is Not a Board Boot Certificate

Research date: 2026-12-29

## From dividing responsibilities to checking the boundary

Our earlier installment explained why coreboot and edk2 can be complementary rather than competing choices: distinguish initial hardware setup from the payload that takes over afterward. The coreboot documentation describes exactly that separation, while deliberately avoiding a mandated subsequent boot process. [R01] This installment adds a practical question: what evidence should connect those two responsibilities before anyone calls a particular board compatible?

Imagine a firmware team preparing a replacement startup image for a development board. Its build finishes successfully, and the output includes coreboot plus an edk2 payload. A colleague asks whether this means the board will now boot a UEFI operating-system installer. The responsible answer is: the build is a useful milestone, but that conclusion needs different evidence. This is a hypothetical scenario, not a report of a tested system.

No application or hardware experiments were executed.

## Two jobs, and an agreement between them

Here, a *payload* means the software to which coreboot passes control after its hardware-initialization work. The documentation says coreboot carries that software in firmware storage; it does not prescribe one universal boot experience. [R01] That explains the division of labor, not whether a chosen image actually initializes a particular board correctly.

The edk2 UefiPayloadPkg README describes a Universal Payload intended to generate an EFI environment for different bootloaders. [R03] For this discussion, UEFI means Unified Extensible Firmware Interface: the firmware environment the team wants its installer to use. The important distinction is between the package's intended role and evidence that one selected combination fulfills that role on the team's hardware.

The README also lists two binary formats, ELF and FIT, with ELF marked as the default, and associates both with HOB handoff. Its ELF diagram labels a payload entry point with HOB input. [R03] Think of a binary format as the packaging of the program. Think of a HOB, or Hand-Off Block, as handoff information, not a magic command that makes two components compatible.

These excerpts identify an interface boundary. They do not provide a complete board-specific recipe. In particular, a listed format does not establish that every coreboot configuration accepts it, and a diagram showing an input does not establish that the input is complete or correct on a board. Those are limits on what this evidence proves, not claims that the documented interface is defective.

## Why the green build result answers a narrower question

The following distinction is engineering reasoning, not an experiment reported by the sources. A successful build answers a question about producing software under the selected build conditions. Board compatibility asks whether that software can perform the intended startup sequence on identified hardware. Treating the first as proof of the second skips the boundary between producing an artifact and observing its behavior.

A useful analogy is preparing two teams for a relay. Both can be ready individually without demonstrating that they exchange the baton correctly. Here, the documented responsibilities are hardware initialization and payload execution; the handoff information is part of the agreement between them. [R01] [R03] The analogy does not specify the processor state, memory layout, or required records. Those details remain unresolved in the available excerpts.

## A proposed handoff checklist

The checklist below is a proposed review workflow. It is not an official integration procedure, a set of tested settings, or permission to flash hardware.

1. **Name the exact pair.** Record the selected coreboot and edk2 revisions and configuration identifiers. Ask which integration documentation applies to that pair. Avoid using “Universal Payload” as a substitute for identifying the actual components.
2. **Identify the image and entry agreement.** Record which binary format is being proposed, who is expected to recognize it, and where the agreed entry interface is documented. The README's ELF/FIT table is a starting point, not proof of support by the selected producer and consumer. [R03]
3. **Identify the information agreement.** Ask which handoff records the selected payload expects and which component supplies them. Record the authoritative definition and any unresolved mismatch. The excerpt establishes HOB involvement, but not the complete required contents. [R03]
4. **Make ownership visible.** Write down who is responsible for initialization before entry and for the desired boot environment afterward. Use the documented responsibility split to organize questions rather than to assume either stage has already succeeded. [R01] [R03]

## A proposed board-validation checklist

For the hypothetical team's review, keep a separate evidence sheet with these questions:

- **Which target?** Identify the board model, hardware revision, and intended configuration. Mark support evidence as missing until documentation for that target is available.
- **What counts as success?** Define the desired endpoint explicitly: reaching the payload, presenting the intended firmware environment, or starting the chosen installer are different acceptance targets.
- **What would show the handoff occurred?** Plan to collect stage-specific observations that distinguish initialization from payload entry. Do not label a build log as a board boot log.
- **What remains unverified?** List memory behavior, required boot-device access, and installer startup as questions for an appropriately authorized later validation plan, not as capabilities established here.
- **What is the safe next decision?** Require a separate hardware procedure and recovery plan before any eventual flashing. This report supplies neither and performs neither.

## The practical takeaway

This approach helps a team communicate progress without overstating it. “The image builds” can be true while “this board boots our installer” remains unverified. The new contribution is an evidence checklist at the handoff and target boundaries, not a newly validated firmware combination. Keep the documented division of responsibilities, then ask for the specific agreement and observations that bridge it. A successful build is an artifact milestone; a board boot claim needs board evidence.
