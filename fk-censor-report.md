# FkCensorData catalog report

- Source: https://raw.githubusercontent.com/fcensor-data/FkCensorData/main/list_v2.json
- Source SHA-256: `df63d5de8475130f4e8c18058b52e041ec282f3a35ec86d9322e488a8b8af2fe`
- Total unique audio IDs: **3306**
- Records with title: **372**
- Records with artist: **348**
- Records linked to album: **731**
- Records with both title and artist: **344**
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
| FkCensorData_23 | 15 |

## Examples with incomplete metadata

| Audio ID | Storage | Title | Artists | Album | Duration ms |
|---|---|---|---|---|---:|
| 592389 | FkCensorData_22 | — | — | — | 199636 |
| 672687 | FkCensorData_21 | — | — | — | 216320 |
| 739030 | FkCensorData_19 | — | — | — | 226717 |
| 953085 | FkCensorData_21 | — | — | — | 190659 |
| 1944599 | FkCensorData_22 | — | — | — | 200853 |
| 3819018 | FkCensorData_20 | — | — | — | 361169 |
| 5405502 | FkCensorData_15 | — | — | — | 234146 |
| 9285156 | FkCensorData_14 | — | — | — | 217973 |
| 10485385 | FkCensorData_19 | — | — | — | 217227 |
| 14659035 | FkCensorData_12 | — | — | — | 183667 |
| 14659040 | FkCensorData_18 | — | — | — | 259945 |
| 17198343 | FkCensorData_07 | — | — | — | — |
| 17198411 | FkCensorData_05 | — | — | — | — |
| 17198952 | FkCensorData_14 | — | — | — | 157280 |
| 17902234 | FkCensorData_21 | — | — | — | 189440 |
| 17926956 | FkCensorData_14 | — | — | — | 269087 |
| 19014032 | FkCensorData_22 | — | — | — | 281964 |
| 21220262 | FkCensorData_05 | — | — | — | — |
| 21287095 | FkCensorData_07 | — | — | — | — |
| 21287097 | FkCensorData_22 | — | — | — | 189013 |
| 21287099 | FkCensorData_06 | — | — | — | — |
| 21926766 | FkCensorData_20 | — | — | — | 201360 |
| 22020621 | FkCensorData_21 | — | — | — | 176601 |
| 23090233 | FkCensorData_15 | — | — | — | 206671 |
| 23090234 | FkCensorData_15 | — | — | — | 176932 |

## Interpretation notes

- Missing title or artist means the source index does not explicitly provide that field.
- Album artist is inherited only when the album explicitly lists named artists.
- No individual track title is invented from an album title or track position.
- FkCensorData audio IDs are not Spotify Track IDs.


## Metadata audit

- Records missing title or artist: **2962**
- Records with linked lyric files: **1460**
- Local Yandex metadata records available: **0**
- Additional titles filled: **0**; artists filled: **0**
- Additional album links: **0**
- Duration-only candidates around 2:35 (150–160 sec): **146**
- Duration candidates are not verified matches.
