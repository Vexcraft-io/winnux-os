# Phase 5 human review checklist — desktop and image baseline

Use this checklist when reviewing the Phase 5 decision package for Winnux 0.1.

**Review package:**

| Document | Path |
| --- | --- |
| ADR (Proposed) | [`docs/adr/0005-desktop-and-image-baseline.md`](../adr/0005-desktop-and-image-baseline.md) |
| Decision package | [`docs/product/PHASE-5-DESKTOP-DECISIONS.md`](PHASE-5-DESKTOP-DECISIONS.md) |
| Package manifest | [`docs/image/manifests/winnux-0.1-desktop-packages.md`](../image/manifests/winnux-0.1-desktop-packages.md) |
| Application manifest | [`docs/image/manifests/winnux-0.1-default-applications.md`](../image/manifests/winnux-0.1-default-applications.md) |

**ADR status rule:** Do **not** mark ADR 0005 as Accepted in the same change set as editorial fixes unless a human explicitly approves acceptance after review. This checklist is for human reviewers.

---

## A. Scope and process

- [ ] Review is based on current `origin/main` plus this documentation branch only.
- [ ] No ADR was flipped to Accepted without explicit human approval.
- [ ] No `winnux-kernel` changes, signing, publishing, or real-disk operations are part of this delivery.
- [ ] Parallel Flatpak/Flathub ADR and Essentials catalog files were not silently rewritten here.
- [ ] Verified facts, conclusions, recommendations, and assumptions are separable in the decision package.
- [ ] No hardware support or “works” claims appear without documented Winnux test evidence.

---

## B. Product alignment (1.4 desktop)

- [ ] Classic **bottom full-width** panel matches PRODUCT-BLUEPRINT (menu/search left; tray/clock right).
- [ ] Centered or floating Windows-11-like dock is **not** the first-run default.
- [ ] Light default + first-class Dark path is acceptable.
- [ ] Winnux branding uses approved assets and does not copy Microsoft identity.
- [ ] Developer Preview labeling on login/desktop is required and clear.
- [ ] Typography/spacing/focus/hover/disabled/warning/error guidance is enough to implement Welcome and shell defaults.
- [ ] Accessibility baseline (keyboard, focus, contrast targets, scaling set, Orca stack, reduced motion, color independence) is accepted or amended in writing.
- [ ] Plasma Login Manager as greeter (not SDDM) is accepted for Fedora 44 alignment, with SDDM-only-as-fallback policy understood.
- [ ] Plymouth + text fallback policy is accepted; boot splash not treated as already verified.
- [ ] Autologin remains off in the product default.

---

## C. Default applications (1.5)

- [ ] Firefox RPM as default browser is accepted.
- [ ] Dolphin, Okular, Gwenview, Dragon, Elisa, KWrite, Spectacle, Ark set is accepted as the single defaults.
- [ ] Plasma Discover + Flatpak backend RPMs accepted as the 0.1 graphical installer infrastructure.
- [ ] Office suite **omission** from the base image is accepted (size/repro rationale).
- [ ] Codec honesty (no RPM Fusion; no untested DRM claims) is accepted.
- [ ] MIME and pin list is acceptable or has written amendments.
- [ ] Update/rollback distinction (RPM-in-image vs future Flatpak apps) is understood.

---

## D. Graphics, firmware, fonts, networking (1.6 image parts)

- [ ] Mesa + Vulkan + libva + intel media driver set is accepted for AMD/Intel DP image.
- [ ] `nvidia-gpu-firmware` and NVIDIA drivers excluded from default image.
- [ ] `linux-firmware`, `amd-gpu-firmware`, `intel-gpu-firmware`, `microcode_ctl` accepted.
- [ ] fwupd present as tooling without claiming tested LVFS workflow.
- [ ] Font set covers English and Swedish intent; optional CJK deferral accepted or rejected with size note.
- [ ] NetworkManager + plasma-nm + PipeWire + firewalld accepted.
- [ ] Connectivity-check package privacy trade-off reviewed (`NetworkManager-config-connectivity-fedora`).
- [ ] Virtual hardware baseline numbers treated as planning, not certified requirements.
- [ ] Physical support labels remain `unknown` until tests exist.
- [ ] Kernel baseline correctly left to `winnux-kernel` (not frozen by this package).

---

## E. Package manifest quality

- [ ] REQUIRED / RECOMMENDED / EXCLUDED classifications are clear.
- [ ] Example NEVRAs labeled as host inventory, not Winnux image pins.
- [ ] EXCLUDED list includes SDDM default, Plasma X11 session, LibreOffice RPM, Snap backend, NVIDIA stack.
- [ ] Competing Fedora `plasma-welcome` autostart risk is acknowledged.
- [ ] Contract-test list is sufficient to start RED implementation work.
- [ ] Image size drivers (Firefox, Mesa Vulkan, firmware) are acknowledged.

---

## F. Security, privacy, recovery

- [ ] No mandatory account or telemetry introduced.
- [ ] Graphical test networking vs headless `-nic none` smoke distinction is clear.
- [ ] Firmware flash vs image rollback limitation is acknowledged.
- [ ] Secrets must not appear in image or docs (spot-check).
- [ ] Greeter and first-boot flows remain offline-capable for language selection (Welcome).

---

## G. Uncertainties the reviewer must explicitly accept or change

- [ ] Plasma Login Manager maturity vs SDDM fallback policy.
- [ ] No graphical Winnux evidence yet (Phase 4 was headless only).
- [ ] Host package versions will drift before image pin.
- [ ] Greeter screen-reader support unverified.
- [ ] Swedish TTS quality limited with espeak-ng.
- [ ] Proprietary multimedia and Widevine unverified / largely unavailable in free codec set.
- [ ] Parallel Flatpak ADR may refine remotes and store UX after merge.

---

## H. Review outcome

Record the outcome in the pull request:

| Field | Value |
| --- | --- |
| Reviewer | |
| Date | |
| Outcome | Approve as Proposed / Approve for Accepted / Request changes |
| Required amendments | |
| Blockers before implementation | |
| ADR 0005 status after review | Remains Proposed / Human-approved Accepted (separate commit) |

### Sign-off statement (copy into PR when approving implementation start)

```text
I reviewed the Phase 5 desktop and image decision package. Recommendations for
TODO 1.4, 1.5, and image-relevant 1.6 are acceptable to start RED contracts and
desktop image integration, subject to the amendments listed in the PR.
I understand that no graphical or hardware capability is verified yet.
```

---

## I. Suggested PR description fields (AGENTS.md template)

When opening the documentation PR, include:

1. **Problem** — 0.1 desktop/app/graphics choices still open.  
2. **Solution** — Proposed ADR 0005 + decision package + manifests + checklist.  
3. **Affected components** — documentation only.  
4. **Risks** — wrong greeter or app choice costs rework; mitigated by Proposed status.  
5. **Tests performed** — documentation language test; no image/QEMU graphical tests.  
6. **Tests not performed** — all runtime verification.  
7. **Tested hardware** — none (docs only).  
8. **Rollback plan** — revert the documentation PR.  
9. **Upstream status** — Fedora 44 PLM/Mesa references as packaging guidance only.  
10. **AI usage** — disclose agent-assisted drafting of this package.
