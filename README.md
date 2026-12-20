# VFX1 – Sci-fi weapon (Unreal Engine 5.9, Niagara)

Tema igre: **Sci-fi weapon** – pucačina u znanstveno-fantastičnom okruženju (metalni hodnici, oklopljeni neprijatelji).
Ista tema vrijedi za DZ1, DZ2 i projekt.

Projekt: `VFX/VFX.uproject` (Unreal 5.9). Sav DZ1 sadržaj je u `VFX/Content/VFX/DZ1`.

## DZ1 – Bullet Impact

**Događaj:** metak pogađa metalnu površinu. Igrač treba odmah vidjeti *gdje* je pogodio i da je pogodio *metal* (iskre, a ne prašina ili krv). Kod teškog oružja treba osjetiti da je udarac jači.

**Referenca:** _TODO: dodaj link na video/GIF pogotka metka u metal iz igre (npr. YouTube s vremenskom oznakom)._

**Video efekta:** _TODO: link na kratki video (YouTube/Drive) – video nije u repozitoriju._

![Timeline – tamna i svijetla pozadina](Docs/DZ1/03_timeline_dark_light.png)
*Lijevo `NS_BulletImpact`, desno `NS_BulletImpact_Heavy`; gore tamni zid, dolje svijetli zid.*

**Faze:**
- Akcija (0–0,1 s): `Flash` – kratki topli bljesak na mjestu pogotka; u istom trenutku izlijeću `Sparks`.
- Potvrda (0,1–0,35 s): `Sparks` lete u konusu od zida, gravitacija ih savija prema podu i boja im se hladi (žuto → crveno); `Debris` (tamni komadići metala) padaju.
- Slijeganje (0,35–0,9 s): `Smoke` se širi (×2,2), lagano diže i nestaje (alfa → 0).

| Sloj | Uloga | Ključni modul |
|------|-------|---------------|
| Flash | glavni trenutak pogotka | Spawn Burst Instantaneous (1), Scale Sprite Size (krivulja 0,6 → 1,4), Scale Color alfa 1 → 0, Additive materijal |
| Sparks | energija, „metal je pogođen” | Spawn Burst (18), Add Velocity (konus 80° oko normale), Gravity Force, Drag, Sprite Renderer **Velocity Aligned** + Scale Sprite Size By Speed (izdužene iskre), Scale RGB žuto → crveno |
| Smoke | slijeganje + srednji ton koji drži efekt čitljivim na svijetloj pozadini | Spawn Burst (5, kašnjenje 0,02 s), Shape Location (sfera), Scale Sprite Size (0,7 → 2,2), Translucent materijal, alfa 0 → 1 → 0 |
| Debris | tamni komadići metala – čitljivi na svijetloj pozadini | Spawn Burst (6), Add Velocity (konus 60°), Gravity Force, Unaligned sprite, tvrđi rub (Hardness 0,8) |

Svi emitteri: **Emitter State → Loop Behavior = Once** (efekt je jednokratan), nestajanje kroz **Scale Color** (alfa krivulja → 0). Size over Life (Scale Sprite Size) je na `Flash` i `Smoke`, a kod `Sparks` veličina ovisi o brzini.

**Čitljivost na tamnoj i svijetloj pozadini:** `Flash` i `Sparks` su Additive (jako se vide na tamnom), a `Smoke` (srednje siva) i `Debris` (tamni) su Translucent pa daju kontrast na svijetloj pozadini – vidi donji red na slici.

**Materijali** (`VFX/Content/VFX/DZ1/Materials`):
- `M_FX_Additive` – Unlit, Additive. Mekani krug = `SphereMask(TexCoord, 0.5)`, boja i alfa dolaze iz **Particle Color** (pa Niagara upravlja bojom i nestajanjem), **DepthFade** da sprite ne reže zid oštro (soft particles).
- `M_FX_Translucent` – isto, ali Translucent: Particle Color RGB → Emissive, maska × alfa × DepthFade → Opacity.
- Instance: `MI_FX_Glow` (Flash, Sparks, HeatGlow), `MI_FX_Smoke` (Hardness 0), `MI_FX_Debris` (Hardness 0,8).

![M_FX_Additive](Docs/DZ1/01_M_FX_Additive.png)
![M_FX_Translucent](Docs/DZ1/02_M_FX_Translucent.png)

**Varijanta:** `NS_BulletImpact_Heavy` – pogodak teškog kalibra (npr. snajper / railgun). Promijenjeno:
- veličina ≈ 1,6–1,7× (Flash 20–24 → 34–40, Smoke 12–18 → 20–30, Debris 1,5–2,8 → 2,5–4,5),
- trajanje dulje za ~50 % (Smoke lifetime 0,6–0,9 s → 1,0–1,4 s; cijeli efekt ~0,9 s → ~1,4 s),
- toplija paleta iskri (narančasto-crvene) i više iskri/krhotina,
- **novi sloj `HeatGlow`** – užareno narančasto mjesto na zidu koje se polako hladi (1,1 s) – poruka „ovo je bio jak metak”.

Unreal nema Prefab Variant; ekvivalent je zaseban Niagara sustav s istim slojevima i promijenjenim vrijednostima (oba su generirana istom skriptom, samo s drugom konfiguracijom: `Scripts/DZ1/cfg_base.json` i `Scripts/DZ1/cfg_heavy.json`).

**Scena:** `VFX/Content/VFX/DZ1/L_DZ1_BulletImpact` – tamni i svijetli zid, na svakom osnovni efekt i varijanta (Niagara Actor, **Auto Activate** = Play on Awake). Kamere `Cam_Dark`, `Cam_Light`, `Cam_Overview`. `PP_ManualExposure` isključuje auto-ekspoziciju da tamna pozadina ostane tamna. Ponovno pokretanje: u Niagara editoru gumb **Reset**/Play, u levelu **Simulate** ili desni klik na actor → Reset.

**Demo u Play modu (`BP_ImpactSpawner`):** otvori `L_DZ1_BulletImpact` → **Play** (Alt+P) → klikni u viewport, nišani mišem u zid (WASD za kretanje) i pritisni:
- **1** → `NS_BulletImpact`
- **2** → `NS_BulletImpact_Heavy`

Kako radi (Blueprint `VFX/Content/VFX/DZ1/BP_ImpactSpawner`):
1. `Event BeginPlay` → **Enable Input** (actor prima tipke od Player Controllera 0) + Print String s uputom.
2. `Key 1` / `Key 2` (Pressed) → funkcija **FireImpact** s odgovarajućim Niagara sustavom.
3. `FireImpact`: **Get Player Camera Manager** → lokacija i smjer kamere → **Line Trace By Channel** (Visibility, 100 m) → ako je pogodak: **Break Hit Result** → **Spawn System at Location** na `ImpactPoint + ImpactNormal × 4` s rotacijom **Make Rot from Z(ImpactNormal)** – efekt emitira duž lokalne osi Z, pa ga tako okrenemo od zida (isto kao „projektil” koji pogodi površinu). Auto Destroy = true, pa se komponenta sama obriše kad efekt završi.

**Izvori:**
- Unreal Engine 5.9 Niagara predlošci emittera: *OmnidirectionalBurst* (Flash, Smoke, HeatGlow) i *DirectionalBurst* (Sparks, Debris) – vrijednosti, krivulje i materijali promijenjeni.
- Bez vanjskih tekstura – maska je proceduralna (SphereMask).
- AI: Claude (Anthropic) – pomoć pri izradi; materijali, Niagara sustavi i level složeni su Python skriptama kroz Unreal editor (`Scripts/DZ1`), a svaki korak sam pregledao i mogu ga objasniti/promijeniti u editoru.
- Reference iz uputa: CrocoWarrior VFX breakdown (80.lv), Unity Learn – Add VFX to your game.

## Projekt – plan

**Tema igre:** Sci-fi weapon – top-down/FPS pucačina u industrijskoj svemirskoj stanici.

**Paleta (3–4 boje):**
- Hot orange `#FFA040` – iskre, vatra, pogodak
- Energy cyan `#40E0FF` – laser, punjenje oružja, hologrami
- Gunmetal `#2A2D33` – metal, krhotine, tamni elementi
- Smoke grey `#8A8A90` – dim, para

**Efekti:**
1. Bullet Impact – pogodak metka u metal (DZ1)
2. Charged Laser – nabijeni laser: tekstura koja teče + Fresnel + čestice punjenja (DZ2)
3. Flickering Hologram – treperavi hologram na zidu (ambijent)
4. Overheat – izobličenje slike i para kad se oružje pregrije (ekran)
