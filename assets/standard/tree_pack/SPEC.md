# tree_pack: Tropical Landscape Trees, Avenue Royal Palms & Patio Specimen Planters (Standard Kit asset #93) · v1

Curated exterior landscape and courtyard botanical kit engineered for Indian residential, commercial, and hospitality architectural films. Includes an iconic flowering Gulmohar + Frangipani raised planter bed cluster, an avenue pair of Cuban/Indian Royal Palms in circular cast-iron tree grates, and a trio of architectural patio specimen planters (Fiddle-leaf fig, Umbrella tree, and Swiss cheese plant).

Build command:
```bash
cd /tmp && /Users/devwaghela/bpyenv/bin/python "/Users/devwaghela/JIVO DESK/Claude-code-Cloud/assets/standard/tree_pack/build.py"
```

---

## 1. Variants (roots in `tree_pack.glb` / `tree_pack.blend`)

| Root | Variant | Planter / Base Footprint W × D (mm) | Outer Envelope W × D × H (mm) | Tris | Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `STD_tree_pack__tropical_gulmohar_plumeria_cluster` | Gulmohar & Plumeria Cluster | 2,880 × 1,930 × 465 | 3,451 × 3,114 × 4,729 | 17,500 | Flowering Indian tropical courtyard/roadside cluster |
| `STD_tree_pack__royal_palm_avenue_pair` | Royal Palm Avenue Pair | 3,440 × 1,790 × 140 | 5,636 × 3,746 × 6,922 | 29,224 | Formal hotel / corporate avenue entrance palms |
| `STD_tree_pack__potted_ficus_monstera_set` | Potted Ficus & Monstera Set | 2,340 × 940 × 620 | 2,490 × 934 × 2,354 | 24,064 | Balcony, lobby & terrace architectural planters |

*All 3 variants are co-located in `tree_pack.blend` and `tree_pack.glb` with clear X offsets (-4.20 m, 0.00 m, +4.00 m). Total combined triangles: **70,788 tris** (≤ 80,000 tris budget).*

---

## 2. Real Dimensions & Botanical / Architectural Sources
- **Krishen, Pradip (2006) — *Trees of Delhi: A Field Guide*:**
  - *Delonix regia* (Gulmohar / Royal Poinciana): Spreading umbrella-like crown with wide sub-horizontal limbs, buttressed grey-brown trunk, bipinnate feathery emerald leaves, and dense corymbs of scarlet-orange 5-petalled blossoms (~4.5 m semi-mature courtyard specimen).
  - *Plumeria alba* (White Frangipani / Champa): Sculptural small tropical tree (~2.2 m H) with thick succulent grey-green dichotomous branches, terminal rosettes of glossy oblanceolate leaves, and fragrant white 5-petalled flowers with golden-yellow throats.
  - *Roystonea regia* (Cuban / Indian Royal Palm): Stately solitary avenue palm (~5.9–6.5 m H) with smooth light-grey columnar trunk exhibiting a subtle mid-height fusiform swelling and dark leaf-scar rings, topped by a 1.2 m glossy bright-green crownshaft and plumose arching pinnate fronds (~1.85–1.95 m length).
- **CPWD Horticulture & Landscape Design Manual & ACO / WSatu Cast Iron Tree Grates:**
  - Raised stone masonry planter bed: 2,800 × 1,850 × 450 mm dressed laterite stone wall with 240 × 55 mm overhanging bullnose sandstone coping slabs.
  - Circular cast-iron tree grates: Ø1,240 mm heavy-duty ductile iron concentric slotted rings with 12 radial load ribs and granite cobble collar rings.
- **Architectural Pottery & Interior/Patio Planter Specifications:**
  - Handcrafted rolled-rim terracotta amphora planter: Ø680 × 620 mm with drainage saucer and white river pebble mulch housing multi-stem *Ficus lyrata* (~2.35 m H).
  - Fluted matte charcoal ceramic cylinder pot: Ø480 × 580 mm with 24 vertical tactile flutes housing braided 3-stem *Schefflera arboricola* (~1.95 m H).
  - Ribbed warm sandstone planter bowl: Ø560 × 440 mm with coir totem pole housing fenestrated *Monstera deliciosa* (~1.65 m H).

---

## 3. What is Modelled
- **Variant 1 (`tropical_gulmohar_plumeria_cluster`):**
  - Dressed laterite stone planter bed with base skirt, bullnose sandstone coping, dark mulched soil, and 5 groundcover tropical fern clumps.
  - Gulmohar tree (~4.58 m H): Flared root buttresses, leaning main trunk, 6 primary limbs + 12 forked secondary branches, 19 sculpted organic bipinnate foliage pads, and vibrant scarlet + golden-orange blossom clusters crowning the umbrella canopy.
  - Plumeria tree (~2.20 m H): Succulent dichotomous forked branches, terminal rosettes of 40 lance-shaped leaves, and 25 white/yellow-eyed Frangipani blossoms.
  - 2 adjustable solid brass spike landscape uplights with warm LED emitter lenses.
- **Variant 2 (`royal_palm_avenue_pair`):**
  - Granite plaza plinth (3,400 × 1,750 × 140 mm) with perimeter curb, recessed soil pits, granite collars, and 2 circular cast-iron slotted tree grates (Ø1,240 mm).
  - 4 flush recessed brass LED uplights integrated into the tree grates.
  - Pair of Royal Palms (6.55 m and 5.95 m tall): Columnar grey trunks with authentic mid-height fusiform swell and 13 leaf-scar rings, 1.20 m smooth emerald crownshafts, central emerging spear spikes, and 28 full 3D pinnate fronds (rachis + V-folded plumose leaflets).
- **Variant 3 (`potted_ficus_monstera_set`):**
  - Specimen A (*Ficus lyrata*): Rolled-rim terracotta amphora pot + saucer, white pebble mulch, 4 woody stems, and 60 sculpted violin-shaped glossy fiddle leaves.
  - Specimen B (*Schefflera arboricola*): 24-flute matte charcoal ceramic cylinder pot, 3-stem braided trunk, 9 petioles, and 63 palmately whorled umbrella leaflets.
  - Specimen C (*Monstera deliciosa*): Horizontally ribbed sandstone bowl, coir moss totem pole, aerial roots, 10 arching petioles, and 10 fenestrated heart-shaped Swiss-cheese leaves.

---

## 4. Materials
- **Barks & Crownshaft:** `tp_bark_gulmohar` (#5A4D41), `tp_bark_plumeria` (#746D63), `tp_bark_royal_palm` (#8E8B84), `tp_palm_crownshaft` (#3B6E2C), `tp_bark_ficus` (#635346).
- **Foliage & Flowers:** `tp_leaf_gulmohar`, `tp_blossom_scarlet` (#D9381E), `tp_blossom_gold` (#F28500), `tp_leaf_plumeria`, `tp_flower_plumeria` (#FAF6E8), `tp_palm_leaflet`, `tp_leaf_ficus`, `tp_leaf_schefflera`, `tp_leaf_monstera`.
- **Hardscape & Planters:** `tp_stone_laterite` (#8C5843), `tp_stone_coping` (#A89F91), `tp_granite_plaza` (#7D7B76), `tp_cast_iron_grate` (#2A2C2E), `tp_terracotta` (#B85D3B), `tp_ceramic_charcoal` (#2D3033), `tp_ceramic_sand` (#C8B9A6).
- **Soil & Lighting:** `tp_soil_mulch`, `tp_pebbles_white`, `tp_coir_pole`, `std.M("brass")`, `tp_led_warm`.

---

## 5. Origin & Conventions
- Origin `(0, 0, 0)` is at the ground/floor centre of each variant.
- Front faces `-Y`, Z is up.
- Metres scale, real-world dimensions.
- Total triangle count well under the ≤ 80,000 tris budget.
