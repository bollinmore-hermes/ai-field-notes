# WebSocket and RabbitMQ: Reliable Job Progress After a Disconnect

Edition and research date: December 20, 2026. Beginner report; about 6 minutes. The workflow below is a conceptual design, not a deployed or tested service.

## The question for today

You ask a website to generate a large report. Its progress reaches 60%, then your laptop loses Wi-Fi. When you reconnect, should you start again? Did the original job fail, finish, or keep running?

A broken connection cannot answer those questions. The useful design separates **the connection you watch**, **the message a worker receives**, and **the business result you need**.

Our December 12 report introduced WebSocket and RabbitMQ as different layers, and distinguished publisher confirms from consumer acknowledgements. This installment takes the next step: what should the application do when those layers disagree about what happened?

## 1. Losing the connection is not the same as losing the job

WebSocket is an interface for sending and receiving data over a connection to a server. Its `message` event reports incoming data; its `close` event reports that the connection closed. Neither event, by itself, is a record that your report-generation work completed. [R01][R02][R03]

Imagine a phone call to a colleague who is preparing your document. If the call drops, you know the conversation stopped. You do not know whether your colleague stopped working. Treat the browser connection in the same way.

For the proposed interface, show two separate facts: **Connection: disconnected** and **Job: last known state, running**. Mark the job information as stale instead of silently turning it into “failed” or displaying an old percentage as current.

This is an application-design recommendation. The reviewed WebSocket event descriptions are not a specification for persistent job history, replay, or recovery. A particular server or library may add those features; verify its own contract rather than attributing them to the event names.

## 2. There are two different acknowledgements

An acknowledgement is a signal that a particular stage has accepted responsibility. RabbitMQ distinguishes two directions: publisher confirms concern the producer's interaction with the broker, while consumer acknowledgements concern the broker's interaction with a consumer. These mechanisms do not know each other's state. [R04]

In our report example, the server is the **producer**: it submits work. A **worker** is the program that receives that work and generates the report. RabbitMQ is the **broker** between them.

A publisher confirm is not a message saying “your PDF is ready.” Keep **submitted to the broker**, **being processed**, and **result available** as different application states. Do not let a successful first step stand in for the last one. [R04]

The same care applies on the worker side. RabbitMQ's reliability guidance says a consumer should acknowledge only after doing what it needs to do with a delivery, such as recording it in a data store or forwarding it. After acknowledgement, the broker is free to mark that delivery for deletion. What counts as sufficient handling must be defined by the application. [R05]

## 3. Why a retry can repeat something that already happened

RabbitMQ's work-queues tutorial describes a manual-acknowledgement workflow. If a consumer dies or loses its connection before acknowledging, the broker can requeue the delivery and give it to another consumer. This statement concerns that workflow, not every protocol or acknowledgement mode. [R06]

Now consider a specific failure window:

1. Worker A finishes the report and stores the result.
2. Worker A loses its connection before its acknowledgement reaches the broker.
3. The unacknowledged delivery is handled again by Worker B.

Step 3 does not establish that step 1 never happened. The broker's acknowledgement boundary and the application's stored result are different observations.

This is a **reasoned failure scenario**, not an experiment performed for this article. It explains why retrying a message and repeating a business operation are not equivalent decisions. A retry may be necessary to avoid abandoning work, yet the application must still decide how to handle an existing result.

## 4. Give the job an identity that survives the connection

Our proposed starting point is a server-owned job record. It holds a stable job identifier, an owner, a state, and a result reference. The WebSocket carries updates about that job; it is not the job record itself.

After reconnection, the browser asks the server for the current authorized state of the same job. It does not assume that reconnecting automatically replays everything it missed. It also does not create another job merely because progress updates stopped.

The server should distinguish “this job completed” from “its result is still available.” If the document expired or was removed, tell the reader instead of presenting a broken download as a fresh success.

If users can resubmit a request, consider an **idempotency policy**: repeated attempts for the same intended operation should not create unintended additional effects. A request key can help identify repetition, but a key alone is not a complete solution. Concurrent workers, database writes, retries, and external actions must be coordinated by an implementation that is actually tested.

For example, reusing an existing generated report is not the same problem as avoiding a second email or charge. Keep irreversible actions out of a casual “just try again” loop. These are design requirements to investigate, not guarantees supplied by the reviewed RabbitMQ excerpts.

## 5. What the reader should see

A useful progress screen answers three small questions:

- **Was my request accepted?** Show a job identifier and the acceptance stage the application really knows.
- **What is happening now?** Show the latest known job state and whether the status connection is current or stale.
- **What should I do next?** Offer a status refresh or result link before inviting the user to create duplicate work.

After a disconnect, a helpful message is: “Connection lost. Your job may still be running. Reconnecting to check its status.” If the fresh server lookup cannot determine the outcome, say that the result is unknown; do not manufacture completion or failure.

A progress percentage also needs a defined meaning. Counting processed items is different from predicting time remaining. This report proposes no universal progress formula and makes no latency claim.

## 6. A small adoption checklist

Before relying on this design, exercise the cases that matter: disconnect only the browser; stop a worker before storing the result; stop it after storing the result but before acknowledgement; deliver the same job again; and reconnect after the result expires.

Check authorization again when reading job status and downloading a result. Knowing a job identifier should not be treated as permission to read another person's document.

Also verify the chosen queue type, persistence settings, replication and confirmation behaviour for the deployment. This pass did not establish a complete broker-restart durability configuration. Neither a confirm nor a familiar setting name is a substitute for verifying that full configuration.

## The takeaway

Use WebSocket to carry status updates and RabbitMQ's acknowledgement mechanisms according to their actual boundaries. Keep the application's job identity, stored state and business effects explicit. When the connection returns, reconcile what happened instead of pretending that connection health tells the whole story.

No broker deployment, WebSocket application, failure-injection test or exactly-once benchmark was executed for this report. The evidence supports the component boundaries; the proposed end-to-end workflow still needs implementation and testing.
