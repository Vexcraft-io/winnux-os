# Phase 3 image foundation — test evidence

- **Datum:** 2026-07-25
- **Branch:** `feature/phase-3-image-foundation`
- **Bas:** PR #2-commit `00346b5cbbad8e8a34b38f636a9e07f46de27cd6`
- **Omfattning:** minimal Fedora/bootc OCI-image, inte en färdig OS-image

## Verifierade resultat

### Basimage

Registryinspektion av:

`quay.io/fedora/fedora-bootc@sha256:19a98766eb2c6ecc30aafd2d8fe1e0ae3b05f6030dca9d9c063a10df26792820`

visade:

- arkitektur: `amd64`,
- amd64-manifest: `sha256:2162e41f1678b7ed289135354be661c3ef96712fcf6ff82a6e41682888dd6c7c`,
- OCI-version: `44.20260725.0`,
- bootc: `1.16.4`,
- observerat kernelpaket: `7.1.4-204.fc44.x86_64`,
- `containers.bootc=1`,
- `ostree.bootable=true`.

OCI-standardlabeln för basdigest använder amd64-manifestet. Winnux-labeln för den låsta build-inputen använder indexdigesten ovan.

Basens `bootc container lint` rapporterade 13 passerade och 1 hoppad kontroll.

### Winnux OCI-image

`scripts/build-base-image.sh` byggde `localhost/winnux-base:0.1-dev` rootless och verifierade:

- arkitektur `amd64`,
- Winnux-release `0.1`,
- releaseklass `developer-preview`,
- Fedora 44 `os-release` oförändrad,
- exakt basdigest i OCI-label,
- `bootc container lint` passerad.

### Reproducerbarhet

`scripts/check-image-reproducibility.sh` körde två separata `--no-cache`-byggen med fast source date epoch och omskrivna lagertimestamps. En separat inspektionssnapshot sparades omedelbart efter respektive bygge för att senare taggändringar inte skulle kunna skriva över beviset.

Resultat:

- identiskt image-ID: `281e6a3a2160c0c5a74526d1ca9fe37c05b2b304e033465b539aecf31a057f24`,
- identiska RootFS-lager,
- identisk created-metadata.

Detta bevis gäller endast den minimala imagen utan ytterligare DNF-paket.

### Regressionstest

En ren builderkörning gav:

- 71/71 Welcome-byggsteg,
- 14/14 CTest inklusive `winnux-image.definition`,
- C++-flaggor `-Wall -Wextra -Wpedantic -Werror`,
- produktionsbyggnad med `BUILD_TESTING=OFF`.

Image-definitionstestet omfattar tolv kontrakt, däribland explicit `linux/amd64`, standardiserad OCI-basproveniens, fail-closed-beteende för malformed metadata och optimerad Python samt avvisning av identiska reproducerbarhetsreferenser före bygge.

## QEMU-försök och blockerare

Värden hade `/dev/kvm` men saknade QEMU och virtiofsd. Sudo var inte tillgängligt utan lösenordsdialog.

Det officiella `bcvk` 0.18.0-arkivet hämtades och dess publicerade SHA-256 verifierades. QEMU 10.2.2, virtiofsd 1.14.0 och OVMF extraherades tillfälligt från Fedora 44-RPM:er under `/tmp` utan installation i värdsystemet. Verktygsbinärerna kunde startas i ett unprivilegierat bubblewrap-namespace.

bcvk kunde däremot inte slutföra sin Podman-setup med den tillfälliga namespace-lösningen eftersom Podman behövde skriva till `/run/user/1000/libpod`. Försöket stoppades innan VM-start. Alla temporära verktyg och testcontainers raderades.

Detta räknas **inte** som QEMU-boot eller UEFI-verifiering.

## Ej genomfört

- QEMU/KVM-boot,
- UEFI/OVMF-boot,
- grafisk inloggning,
- KDE Plasma/Wayland,
- Winnux Welcome inne i systemimagen,
- nätverkstest i VM,
- update och rollback,
- diskimagegenerering,
- fysisk hårdvara,
- installerar- eller diskoperationer.

## Nästa verifieringskrav

En godkänd värd eller CI-runner behöver QEMU, KVM, virtiofsd och OVMF. Nästa test ska använda en uttryckligt temporär virtuell disk eller bcvk:s ephemeral-läge, spara console/journal och tydligt skilja direkt kernelboot från UEFI-boot.
