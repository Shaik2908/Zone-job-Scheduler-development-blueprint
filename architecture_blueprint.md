# Cloud, Security & IoT Deployment Blueprint

This blueprint describes how the Smart City Operations platform deploys the
**scheduler and Banker's-Algorithm engine from Part 1** — the fixed
FCFS/SJF/SRTF/Round-Robin/Priority scheduler, the Peterson's-Algorithm-protected
synchronization logic, the Banker's Algorithm deadlock-safety check, and the
paging/segmentation memory translator — across three zone controllers and a
central Smart City Operations dashboard.

---

## Task 9 — Distributed architecture and communication plan

### Architecture choice: Hybrid

The platform uses a **Hybrid** architecture: each zone controller runs the
**scheduler and Banker's-Algorithm engine from Part 1** locally as an
independent compute core (peer-like autonomy for local scheduling and
deadlock-safety decisions), while all three zone controllers report up to,
and take coordination commands from, a central Smart City Operations
dashboard (a client-server relationship for cross-zone coordination).

- **Transparency** — Zone controllers expose a uniform API to the dashboard
  regardless of which physical zone or hardware they run on, so operators
  interacting with the dashboard do not need to know which zone controller
  instance of the Part 1 engine actually ran a given job.
- **Fault tolerance** — Because each zone controller runs its own instance of
  the Part 1 engine and keeps scheduling locally, Zone-A can keep dispatching
  and safety-checking its own jobs even if the dashboard or Zone-B is
  temporarily unreachable; only cross-zone coordination is lost, not local
  operation.
- **Scalability** — New zones can be added as additional peer-like zone
  controllers, each running its own copy of the Part 1 engine, without
  redesigning the central dashboard, and the dashboard can scale horizontally
  behind a load balancer since it is a stateless client-server tier.
- **Single point of failure** — A pure client-server design would make the
  dashboard a single point of failure for all scheduling; the hybrid design
  avoids this because the Part 1 engine's scheduling and Banker's-Algorithm
  decisions happen locally on each zone controller and do not require the
  dashboard to be reachable.

### Data flow (a): zone controller pushes a real-time public-safety alert to the dashboard

- **Sync/async:** Asynchronous (fire-and-notify; the zone controller must not
  block waiting for the dashboard's response before continuing local
  scheduling).
- **Protocol:** MQTT.
- **Reasoning:** MQTT's lightweight publish/subscribe model gives low-latency,
  low-overhead delivery over potentially constrained zone-controller network
  links, and its QoS levels let public-safety alerts be marked for
  at-least-once delivery without the zone controller needing to hold a
  long-lived synchronous connection to the dashboard.

### Data flow (b): zone controller uploads its full day's sensor log for archival

- **Sync/async:** Asynchronous (a large batch upload run as a background job,
  independent of the zone controller's real-time scheduling loop).
- **Protocol:** HTTPS.
- **Reasoning:** HTTPS is well suited to large, infrequent, non-time-critical
  bulk transfers — it supports reliable delivery over TCP, resumable/chunked
  transfer, standard authentication (mutual TLS or bearer tokens), and
  encryption in transit, none of which the log archive needs to happen in
  real time to benefit from.

---

## Task 10 — VPC-based network boundary for the three zones

### Design: one VPC per zone (three VPCs total)

Zone-A, Zone-B, and Zone-C each get their **own VPC**, with the Smart City
Operations dashboard in a fourth, central VPC. This is justified by:

- **Logical isolation** — Each zone's VPC has its own private IP address
  space and routing table, so Zone-A's resources (including its instance of
  the Part 1 engine) are logically separated from Zone-B's and Zone-C's by
  default; nothing in Zone-B can address Zone-A's resources unless a route is
  explicitly created.
- **Customizability** — Because each VPC is independently configurable, each
  zone can tune its own subnetting, security-group rules, and NACLs to its
  own traffic pattern (e.g., Zone-B's larger sensor fleet can use a bigger
  subnet range and stricter throughput-based security-group rules) without
  those settings affecting Zone-A or Zone-C.

### The control that actually enforces the Zone-A / Zone-B boundary

The enforcing control is a **security-group rule on Zone-A's VPC**: Zone-A's
security group is configured with **no inbound rule permitting traffic from
Zone-B's VPC CIDR range**, and no VPC-peering or transit-gateway route exists
between Zone-A's VPC and Zone-B's VPC at all. Because no route exists between
the two VPCs, and the security group would deny the traffic even if a route
did exist, Zone-B's resources cannot reach Zone-A's resources directly. (The
dashboard only ever consumes data that has already been permitted through
this boundary — it does not itself enforce it.)

---

## Task 11 — Network-security objectives and controls

| Objective | Control / technology | How it defends this platform |
|---|---|---|
| Protect sensitive data | AES-256 encryption at rest (e.g., AWS KMS-managed volume encryption) | Sensor logs and job data stored by the Part 1 engine on each zone controller's disk are unreadable if the underlying storage is ever removed or accessed outside the platform. |
| Authentication | Mutual TLS (mTLS) with per-device client certificates | Every zone controller and dashboard client must present a certificate signed by the platform's private CA before a connection is accepted, so only genuine platform components — not an arbitrary device — can even start a session. |
| Authorization | Role-based access control (RBAC), enforced via the IAM roles in Task 12 | Once authenticated, a caller's IAM role (e.g., Zone Operator vs. Auditor) determines exactly which API operations and data it may invoke, preventing an authenticated-but-unauthorized caller from, say, altering scheduling parameters. |
| Prevent cyber attacks | Web Application Firewall (WAF) in front of the dashboard's public API | The WAF filters common attack patterns (SQL injection, malformed payloads, credential-stuffing rate spikes) before they reach the dashboard or any zone controller, reducing the platform's exposed attack surface. |
| Secure communication | TLS 1.3 for all zone-controller-to-dashboard traffic | Alerts, sensor uploads, and coordination commands are encrypted in transit end-to-end, so a network-level eavesdropper on the path between a zone controller and the dashboard cannot read or tamper with the payload. |
| Ensure availability | Multi-AZ deployment with auto-scaling and health-check-based failover for the dashboard tier | If one availability zone hosting the dashboard fails, health checks route traffic to healthy instances in another AZ, so zone controllers can continue reporting and the platform stays reachable during a partial outage. |

---

## Task 12 — IAM role table and data-protection map

### IAM role table

| Role | Permissions |
|---|---|
| Zone Operator | Read/write access to their own zone's Part 1 engine job queue (submit jobs, view scheduling results); read-only access to their own zone's Banker's-Algorithm safety state; no access to other zones' data. |
| City Dashboard Admin | Read access to aggregated data from all three zone controllers; permission to configure dashboard-level alert routing and user accounts; no permission to directly modify a zone controller's local scheduling parameters. |
| Auditor | Read-only access to historical logs across all zones and the dashboard (scheduling reports, Banker's Algorithm decisions, access logs); no write permissions anywhere in the platform. |

### Data-state protection map

| Data state | Protection technique | Concrete example |
|---|---|---|
| At rest | AES-256 disk/volume encryption with keys managed by a cloud KMS | The `JOBS` list and per-job scheduling history the Part 1 engine writes to a Zone-B controller's local storage are encrypted on disk. |
| In transit | TLS 1.3 (paired with the MQTT/HTTPS protocols chosen in Task 9) | A public-safety alert generated by the Part 1 engine's scheduling of a Zone-A sensor job is TLS-encrypted for its whole MQTT trip to the dashboard. |
| In use | Process/memory isolation (the engine's process runs in its own container with no shared memory with other tenants, plus the paging/segmentation boundaries from Task 7) | While the Part 1 engine is running the Banker's Algorithm safety check in memory on a zone controller, that computation happens inside an isolated container process, and the paging/segment tables from Task 7 keep its memory pages/segments from being addressable by any other process on the host. |

---

## Task 13 — IoT connectivity and architecture-layer mapping

### Sensor/device types and communication technology

| Device type | Communication technology | Justification |
|---|---|---|
| Traffic-camera trigger | Wi-Fi | Traffic cameras are fixed-location, mains-powered, and need to move higher-bandwidth trigger/metadata traffic, which Wi-Fi comfortably supports over a short zone-local range. |
| Environmental sensor (air quality / temperature) | LoRaWAN | Environmental sensors are often battery-powered and spread across a wide zone area sending small, infrequent payloads, which fits LoRaWAN's long-range, low-power, low-bandwidth profile. |
| Wearable public-safety device | NB-IoT | A wearable carried by field personnel needs wide-area, low-power connectivity that works over cellular infrastructure beyond a single zone's local network, which NB-IoT is purpose-built for. |

### IoT architecture layers mapped to this platform

| IoT layer | Platform component |
|---|---|
| Physical Environment | The physical zones themselves (Zone-A, Zone-B, Zone-C streets/intersections/public spaces being monitored). |
| Perception/Device | The traffic-camera triggers, environmental sensors, and public-safety wearables listed above. |
| Gateway | A per-zone IoT gateway device that aggregates local sensor traffic (Bluetooth/Wi-Fi/LoRaWAN/NB-IoT) and forwards it to the zone controller over the zone's local network. |
| Network Communication | The MQTT/HTTPS links (Task 9) carrying data from each zone controller to the central dashboard, secured with TLS (Task 11). |
| Cloud Platform | **The scheduler and Banker's-Algorithm engine from Part 1**, running on each zone controller, which schedules incoming sensor-processing jobs and performs the deadlock-safety checks on shared zone resources. |
| Application | The Smart City Operations dashboard, where operators view alerts, scheduling reports, and safety-check outcomes produced by the Part 1 engine. |

---

## Task 14 — Threats and mitigations

| Threat | Mitigation |
|---|---|
| DDoS flooding against the dashboard's public API, exhausting its ability to accept legitimate zone-controller uploads and alerts | Rate limiting and a cloud-provider DDoS-protection service (e.g., AWS Shield) in front of the dashboard's load balancer. |
| Device spoofing — a rogue device impersonating a legitimate sensor or zone controller to inject false job data into the Part 1 engine's queue | Mutual TLS with per-device client certificates (Task 11), so only devices holding a certificate issued by the platform's CA can authenticate a session. |
| Firmware/software tampering on a zone-controller gateway, altering sensor readings or scheduling inputs before they reach the Part 1 engine | Signed firmware updates with boot-time signature verification, so the gateway refuses to run unsigned or altered code. |
