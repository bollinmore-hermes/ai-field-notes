# Technical Supplement: Evidence Boundaries at the coreboot–edk2 Handoff

Research date: 2026-12-29

## Accepted documentary findings

- coreboot describes its role as hardware initialization followed by transfer of control to a payload carried in firmware storage, without mandating the subsequent boot process. This is a high-level responsibility statement, not a guarantee of completed initialization for an arbitrary board. [R01]
- The corresponding documentation source repeats that statement. R01 and R02 are two representations of the same documentation, not two independent confirmations. [R02]
- UefiPayloadPkg describes a Universal Payload for different bootloaders to generate an EFI environment. Its format table lists ELF as default and FIT as another format, with HOB handoff indicated for both. The supplied ELF diagram labels the payload entry point with HOB input. These facts document intent and an interface shape, not a demonstrated board combination. [R03]

## Semantic corrections

The investigator's claim that HOB transfers control “rather than direct execution” is not supported. The presence of an information structure and the act of transferring execution must not be conflated. The excerpt does not establish the complete entry-state contract or a mandatory sequence of implementation steps. [R03]

The investigator's summary also attributes compatibility specifically to compiling a board support package for the target. That causal formulation is not established by the excerpts and is excluded from the beginner report. Likewise, “different bootloaders” must not be expanded to “all bootloaders and boards.” Format support in the payload documentation does not prove format support in every selected coreboot integration. [R03]

## Proposed review artifact, not implementation instructions

For a later integration review, a useful proposed record would contain: target identity; revision/configuration pair; intended binary format; documented loader and entry agreement; required handoff information and its producer; initialization ownership; desired boot endpoint; and the evidence needed to accept each stage. Unresolved fields should remain explicitly unresolved.

A proposed acceptance progression is artifact produced → target initialization observed → payload entry observed → intended environment observed → selected boot task observed. This is an evidence-organizing inference, not an official prescribed sequence, and no stage beyond documentary review was executed here. A build result cannot substitute for observations in the later categories.

The beginner checklist deliberately asks for authoritative definitions rather than inventing HOB record layouts, firmware-volume arrangements, processor-state requirements, configuration switches, or loader-conversion commands.

## Unresolved gaps

No board or board revision was selected. No pinned coreboot/edk2 pair, complete handoff schema, firmware-volume layout, board support matrix, build transcript, boot log, memory-test result, device enumeration, installer startup, or recovery procedure is in the reviewed evidence. Option ROM behavior is also outside the evidence. No claim of validated interoperability or hardware compatibility follows.

The accepted source excerpts are narrow. They adequately support a conceptual continuation and an explicitly proposed checklist, but not an executable board integration guide. No builds, flashing, application tests, or hardware experiments were performed.
