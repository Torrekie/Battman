# Support policy

Use [GitHub Issues](https://github.com/Torrekie/Battman/issues) for ordinary,
non-sensitive Battman defects and compatibility reports. Search existing issues
first and use a descriptive title. Do not use a public issue for vulnerabilities
or private diagnostics; follow [`SECURITY.md`](SECURITY.md).

Battman 1.1.x support is best-effort, with no response-time SLA. GitHub Issues
handles non-sensitive host, official plug-in, verification, activation,
packaging, and recovery defects. GitHub private vulnerability reporting handles
sensitive reports. Torrekie owns triage, incident response, revocation, and
recovery.

Include the Battman version, Debug/Release build where known, iOS version,
device architecture, installation channel, jailbreak/rootless status, concise
reproduction steps, and the exact result. A plug-in report should also identify
the package source, plug-in ID and version, requested extension points, and
whether the failure happened during import, approval, next-launch activation,
or recovery.

## iOS 17 backup failures after upgrading

[Issue #57](https://github.com/Torrekie/Battman/issues/57) describes a failure
where iCloud or computer backups crash with an `MBDomain` path-prefix error.
The reported iOS 17.0 device had an empty Class 12 container under `Data/System`
with the identifier `systemgroup.com.apple.powerlog`. The genuine Powerlog
system group is Class 13 under `Shared/SystemGroup`. During backup, `MBDomain`
rejected the Class 12 path because it was outside the expected `/private/var/mobile`
root.

TrollStore 2.1.1's app registration code routes `com.apple.security.system-groups`
entries to `MCMSystemDataContainer` with creation enabled. Battman 1.0.3.3
declared the Powerlog identifier in that entitlement, which gives a plausible
creation path at registration time. The report does not establish which call
created the container on that device.
[TrollStore registration code](https://github.com/opa334/TrollStore/blob/2.1.1/RootHelper/uicache.m#L19-L47) ·
[Battman 1.0.3.3 entitlements](https://github.com/Torrekie/Battman/blob/v1.0.3.3/Battman.entitlements#L106-L111)

Battman 1.1.0.2 checks the system-group metadata when locating Powerlog and
ignores paths persisted by older builds. On the reported iOS 17.0 TrollStore
setup, it also attempts to remove the verified empty container
when you confirm **Wipe All Battman Data** in Preferences. This erases your
Battman data and settings. Try a fresh backup afterward. Use the manual steps
below if you want to keep your Battman data or if backups still fail.

### Manual recovery without Battman

The reporter uninstalled Battman 1.0.3.3, removed the confirmed empty container,
then used **Rebuild Icon Cache** and **Respring** in TrollStore. Both backups
succeeded on that device. The sequence has not been independently reproduced.

1. Connect the iPhone to a Mac, select it in Console, then start a backup.
   Look for an `MBDomain` crash from `backupd` (iCloud) or `BackupAgent2`
   (computer backup) saying `/private/var/mobile` is not a prefix of a path
   under `/var/containers/Data/System/`. Note the exact folder from the error.
   [Apple Console guide](https://support.apple.com/guide/console/cnsl1012/mac)
2. Keep affected older builds uninstalled during recovery. With a file manager
   that already has permission to read and write that system directory (such
   as Filza for TrollStore), open the exact folder from the log under
   `/private/var/containers/Data/System/`. In its hidden
   `.com.apple.mobile_container_manager.metadata.plist`, verify that
   `MCMMetadataContentClass` is the integer `12` and `MCMMetadataIdentifier` is
   exactly `systemgroup.com.apple.powerlog`.
   [Filza developer downloads](https://www.tigisoftware.com/default/?p=439)
3. Inspect hidden entries as well. Proceed only if the folder contains the
   metadata plist and the empty skeleton reported in #57 (`Documents`,
   `Library/Caches`, `Library/Preferences`, and `tmp`). Copy that one folder
   to a safe local location outside `Data/System`, confirm the copy, then
   remove the original folder identified in the crash. Leave `Shared/SystemGroup`,
   other container identifiers, and any folder with unexpected contents in place.
4. Check that TrollStore's Persistence Helper is available before rebuilding
   the icon cache. In TrollStore **Settings → Utilities**, run **Rebuild Icon
   Cache**, then reopen TrollStore and run **Respring**. If TrollStore apps
   stop opening, use the existing Persistence Helper's **Refresh App
   Registrations** action.
   [TrollStore settings source](https://github.com/opa334/TrollStore/blob/2.1.1/TrollStore/TSSettingsListController.m#L119-L173) ·
   [TrollStore persistence documentation](https://github.com/opa334/TrollStore/tree/2.1.1#persistence-helper)
5. Run fresh iCloud and computer backups. Check the completion time for both.
   [Apple backup guide](https://support.apple.com/guide/iphone/back-up-iphone-iph3ecf67d29/ios)

If the crash signature differs, the folder is inaccessible, or either metadata
field or the contents do not match, stop before changing system files. If the
same error persists after the steps above, share the redacted error, class, and
identifier in #57. Remove device and container UUIDs from screenshots and logs.

## Plug-in diagnostics and privacy

**More → Plug-ins → Export Diagnostics** produces a plain-text status report.
Battman shows a disclosure before opening the system share sheet. The v1 report
contains:

- Battman version/build and report generation time;
- safe-mode and next-launch third-party activation state;
- installed/quarantined plug-in identifiers and package SHA-256 values;
- package source, trust disposition, and activation state; and
- bounded error domain/code pairs.

It deliberately excludes plug-in files, file contents, localized error text,
filesystem paths, private keys, signing identities, battery measurements, and
device identifiers. The report may still reveal which plug-ins are installed,
so review the text and recipient before sharing. Remove any additional personal
context from screenshots or issue text yourself.

## Maintained scope

Support covers Battman's documented host and package contracts. Third-party authors
own their plug-in code, including its behavior, privacy policy, dependencies, and
support. Battman can help distinguish verification, trust, activation, ABI, and
host-integration failures; it does not certify third-party code as benign or debug
arbitrary private implementations.

TrollStore activation is replacement-TIPA-only for this release scope. Direct
loading of newly imported native code from the app data directory is not a
supported claim. Rooted/rootless system packages should be installed, updated,
and removed through APT/dpkg rather than in-app deletion.

The release's `compatibility-matrix.json` distinguishes verified simulator,
compile, limited device, and artifact-only evidence from community reports.
The declared A11-or-newer/iOS 12-or-newer baseline is not a completed physical
matrix for every device and OS combination. Hardware-backed cards may show
`Unavailable` when their host telemetry is absent; that is a supported state,
not a promise that every metric exists on every device.

GitHub private vulnerability reporting is enabled for the repository as of
2026-08-15. The owner approved this best-effort support scope on 2026-08-20;
an independent private-intake reachability review remains required before the
public plug-in beta gate can pass.
