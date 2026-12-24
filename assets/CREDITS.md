# Materiali usati e licenze

## Foto e modelli: CC0, pubblico dominio
**[Poly Haven](https://polyhaven.com/license)**
- Cieli: `goegap` (Dune), `industrial_sunset_puresky` (Forgia), `kloofendal` (Officina), `qwantani_night_puresky` (Labirinto e Core), `citrus_orchard_road_puresky` (Sandbox), `qwantani_dusk_2_puresky` (il tramonto dietro i palazzi della Città)
- Superfici: `large_sandstone_blocks_01`, `white_sandstone_blocks_02`, `rough_concrete`, `metal_plate_02`, `rusty_metal_02`, `medieval_red_brick`, `factory_brick`, `concrete_floor_worn_001`, `weathered_brown_planks`, `old_wood_floor`, `brushed_concrete`, `asphalt_02`
- Oggetti: rocce `namaqualand_*`, `barrel_03`, `wooden_bucket_01`, `ladder_sectioned_01`, `tool_cart`, `industrial_storage_cart`, `old_military_compressor`, `portable_generator`, `wall_clock`, `hand_truck`, `metal_office_desk`, `metal_stool_01`, `steel_frame_shelves_02`, `planter_box_02`, `potted_plant_02`, `vintage_radio_transceiver`, `exterior_aircon_unit`, `power_box_01`, `utility_box_01`, `plastic_crate_02`

**[ambientCG](https://docs.ambientcg.com/license/)**
- `Rock030`, `Rock035`, `Ground080`, `Marble006`, `Marble012`, `Tiles079`, `Metal009`, `PaintedMetal004`, `Lava004`

Le foto sono state ritoccate (colore, contrasto, misura) da `tools/textures.py` e `tools/cieli.py`. I palazzi della Città, l'architettura dei mondi e le macchine sono originali, fatti con gli script in `tools/mondi/`.

## Caratteri: SIL Open Font License 1.1
Atkinson Hyperlegible Next e Atkinson Hyperlegible Mono (Braille Institute), Oxanium (Severin Meyer), Noto Sans Symbols e Noto Sans Math (Google), ridotti ai soli segni che servono.

## Codice
| Libreria | Licenza | Dove |
|---|---|---|
| three.js 0.188 | MIT | dentro `app/app.js` |
| meshoptimizer (decodificatore) | MIT | dentro `app/app.js` |
| qrcode-generator | MIT | dentro `app/app.js` e `app/docente.js` |
| Basis Universal | Apache 2.0 | `app/basis/` |
| WebXR Input Profiles (mani e controller) | MIT | `app/xr/` |

## Suoni e voce
Effetti, ambienti e musica sono calcolati da `tools/suoni.py`, senza campioni di altri. La voce di Nibble è sintetica: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache 2.0, voci `if_sara` e `af_heart`, registrata con `tools/voci.py`.
