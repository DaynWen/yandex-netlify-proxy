# FkCensorData catalog report

- Source: https://raw.githubusercontent.com/fcensor-data/FkCensorData/main/list_v2.json
- Source SHA-256: `da890c692b9ec1f3906e571d88190f6e34c914f9cee431a304927e2412c1079a`
- Total unique audio IDs: **3307**
- Records with title: **3279**
- Records with artist: **3280**
- Records linked to album: **3259**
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
| FkCensorData_23 | 16 |

## Examples with incomplete metadata

| Audio ID | Storage | Title | Artists | Album | Duration ms |
|---|---|---|---|---|---:|
| 116282135 | FkCensorData_23 | — | — | — | 148747 |
| 153931057 | FkCensorData_11 | — | — | — | 151484 |
| 154026487 | FkCensorData_11 | — | — | — | 207804 |
| 154026488 | FkCensorData_11 | — | — | — | 124082 |
| 154026489 | FkCensorData_11 | — | — | — | 131500 |
| 154026490 | FkCensorData_11 | — | — | — | 137352 |
| 154026491 | FkCensorData_11 | — | — | — | 157074 |
| 154026492 | FkCensorData_11 | — | — | — | 150674 |
| 154026493 | FkCensorData_11 | — | — | — | 342674 |
| 154172393 | FkCensorData_21 | — | — | — | 154752 |
| 154262607 | FkCensorData_19 | — | — | — | 122694 |
| 154295526 | FkCensorData_22 | — | — | — | 98328 |
| 154726087 | FkCensorData_21 | — | — | — | 205558 |
| 154930119 | FkCensorData_20 | — | — | — | 86282 |
| 154930132 | FkCensorData_20 | — | — | — | 89553 |
| 155025088 | FkCensorData_11 | — | Clonnex | — | — |
| 155104794 | FkCensorData_13 | — | — | — | 90813 |
| 155807913 | FkCensorData_01 | — | — | — | — |
| 155869273 | FkCensorData_21 | — | — | — | 143833 |
| 156128394 | FkCensorData_17 | — | — | — | 206028 |
| 156467847 | FkCensorData_20 | — | — | — | 136046 |
| 156901079 | FkCensorData_19 | — | — | — | 126604 |
| 157343141 | FkCensorData_19 | — | — | — | 113847 |
| 157367844 | FkCensorData_13 | — | — | — | 157269 |
| 157788755 | FkCensorData_20 | — | — | — | 201143 |

## Interpretation notes

- Missing title or artist means the source index does not explicitly provide that field.
- Album artist is inherited only when the album explicitly lists named artists.
- No individual track title is invented from an album title or track position.
- FkCensorData audio IDs are not Spotify Track IDs.


## Metadata audit

- Records missing title or artist: **28**
- Records with linked lyric files: **1461**
- Local Yandex metadata records available: **2960**
- Additional titles filled: **2907**; artists filled: **2932**
- Additional album links: **2926**
- Duration-only candidates around 2:35 (150–160 sec): **246**
- Duration candidates are not verified matches.
