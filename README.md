# Arcanum Renaissance · Español

The Spanish translation for the English edition of Arcanum with Renaissance's UAP 2.0.2 (Base and Race Mod) and Dergash Hotfixes 1.2.0. The pack requires a launcher with language pack management. The original 2.5.0 launcher predates that feature.

Choose **Languages → Español → Install** in a compatible launcher. For offline installation, download the ZIP from [Releases](https://github.com/adraenor/arcanum-renaissance-spanish-pack/releases), place it in `modern-ui/language-packs/` and select the ZIP in **Languages**. Check the SHA-256 against the published file. Selecting **Disabled** returns to the underlying English text. Voices stay in their original language.

## Editing the translation

Edit `pack/interface.tsv` as UTF-8 without a BOM. Keep the English key, one tab and the Spanish value on each line. Preserve formatting arguments and tokens such as `@s4@`. In `global/` and `module/`, edit only the text fields of Windows-1252 MES and DLG files. Keep IDs, dialogue conditions, effects and coordinates intact. Check accents, long labels, journal pages and dialogue choices in the game. The module overlay applies to Arcanum only.

Set the pack version in `pack/pack.json`. Run `python3 build.py` with Python 3.10 or later. This builds the ZIP and SHA-256 list in `dist/` entirely offline. Test the ZIP with the launcher before tagging that commit. Publish the exact tested ZIP and checksum, then submit its version and SHA-256 to the [Renaissance catalogue](https://github.com/adraenor/arcanum-modern/tree/main/tools/launcher). Never replace an existing release.

## Credits and terms

Clan DLAN created the original Spanish translation of Arcanum. L@Zar0 adapted V3 for UAP 091225. Arcanum Renaissance contributors adapted that text for UAP 2.0.2 and Dergash Hotfixes 1.2.0 and translated Renaissance's interface, tutorial, journal, housing and contextual help. AID is by SCARaw.

Read the original [V3 notice](pack/notices/Clan-DLAN-V3.txt), [licence](pack/notices/Clan-DLAN-license.rtf), [AID licence](pack/notices/AID.txt) and [input checksums](pack/notices/sources.txt). The V3 notice refers to the GPL and also states that reproduction is prohibited. The original terms are preserved verbatim. This repository grants no additional rights to third-party material. The original game, UAP, installers and voice recordings are not included.
