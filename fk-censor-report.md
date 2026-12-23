# FkCensorData catalog report

- Source: https://raw.githubusercontent.com/fcensor-data/FkCensorData/main/list_v2.json
- Source SHA-256: `26e6dadbc5365e6eaa4c3408d67edc0307d52c389a3ce10b0e72e77a4193afa7`
- Total unique audio IDs: **3462**
- Records with title: **3279**
- Records with artist: **3280**
- Records linked to album: **3260**
- Records with both title and artist: **3279**
- Storage groups: **23**

## Distribution by storage

| Storage | Audio IDs |
|---|---:|
| FkCensorData_01 | 134 |
| FkCensorData_02 | 156 |
| FkCensorData_03 | 151 |
| FkCensorData_04 | 157 |
| FkCensorData_05 | 160 |
| FkCensorData_06 | 151 |
| FkCensorData_07 | 152 |
| FkCensorData_08 | 138 |
| FkCensorData_09 | 149 |
| FkCensorData_10 | 138 |
| FkCensorData_11 | 177 |
| FkCensorData_12 | 150 |
| FkCensorData_13 | 152 |
| FkCensorData_14 | 142 |
| FkCensorData_15 | 157 |
| FkCensorData_16 | 94 |
| FkCensorData_17 | 144 |
| FkCensorData_18 | 161 |
| FkCensorData_19 | 155 |
| FkCensorData_20 | 133 |
| FkCensorData_21 | 135 |
| FkCensorData_22 | 205 |
| FkCensorData_23 | 171 |

## Examples with incomplete metadata

| Audio ID | Storage | Title | Artists | Album | Duration ms |
|---|---|---|---|---|---:|
| 27317244 | FkCensorData_23 | — | — | — | 159126 |
| 27323616 | FkCensorData_23 | — | — | — | 283533 |
| 29508083 | FkCensorData_23 | — | — | — | 160026 |
| 35899923 | FkCensorData_23 | — | — | — | 246000 |
| 36142283 | FkCensorData_23 | — | — | — | 100293 |
| 36986549 | FkCensorData_23 | — | — | — | 166870 |
| 37180433 | FkCensorData_23 | — | — | — | 151255 |
| 37388831 | FkCensorData_23 | — | — | — | 279902 |
| 40038191 | FkCensorData_23 | — | — | — | 179560 |
| 41900824 | FkCensorData_23 | — | — | — | 243856 |
| 43055539 | FkCensorData_23 | — | — | — | 256052 |
| 44805783 | FkCensorData_23 | — | — | — | 155713 |
| 46489657 | FkCensorData_23 | — | — | — | 144493 |
| 46844311 | FkCensorData_23 | — | — | — | 9300 |
| 46950235 | FkCensorData_23 | — | — | — | 123925 |
| 46965245 | FkCensorData_23 | — | — | — | 178376 |
| 47550268 | FkCensorData_23 | — | — | — | 113477 |
| 48591467 | FkCensorData_23 | — | — | — | 198391 |
| 48591836 | FkCensorData_23 | — | — | — | 319091 |
| 48592155 | FkCensorData_23 | — | — | — | 220079 |
| 50571452 | FkCensorData_23 | — | — | — | 180140 |
| 50571459 | FkCensorData_23 | — | — | — | 233251 |
| 52033774 | FkCensorData_23 | — | — | — | 200133 |
| 53151394 | FkCensorData_23 | — | — | — | 230060 |
| 53582334 | FkCensorData_23 | — | — | — | 215249 |

## Interpretation notes

- Missing title or artist means the source index does not explicitly provide that field.
- Album artist is inherited only when the album explicitly lists named artists.
- No individual track title is invented from an album title or track position.
- FkCensorData audio IDs are not Spotify Track IDs.


## Metadata audit

- Records missing title or artist: **183**
- Records with linked lyric files: **1595**
- Local Yandex metadata records available: **2960**
- Additional titles filled: **2907**; artists filled: **2932**
- Additional album links: **2926**
- Duration-only candidates around 2:35 (150–160 sec): **260**
- Duration candidates are not verified matches.
