**Evaluation model: Anthropic Claude (Sonnet 4.5)**

## Step 1: JSON Scores

```json
{
  "coverage": 3,
  "relevance": 3,
  "structure": 3,
  "synthesis": 3,
  "accuracy_evidence": 2,
  "citation_integrity": 1,
  "writing_quality_consistency": 2
}
```

## Step 2: Evaluation Notes

### Overall Assessment

The survey adopts a sensible thematic architecture (background → timeline → efficiency / geometry / dynamics / appearance → applications → open problems) and, in places, articulates genuine trade-offs between explicit splatting, surfel-based representations, and neural refinement. However, it is undermined by three severe problems: (i) the core technical sections are corrupted by unreadable LaTeX and placeholder tokens (e.g., `[40 + lock 00]`), including a plainly incorrect compositing formula; (ii) the citation apparatus is broken — in-text markers run to 112 while the bibliography is an unnumbered bullet list followed by scraped web results, with duplicated entries, absent entries, and demonstrable internal mismatches; and (iii) several passages openly speculate about sources the author appears not to have read ("possibly by Li et al.", "noted in semantic scholar list", "hint from huggingface list", "The Superman reference … hints … perhaps"). Coverage is broad in headings but thin in several major 3DGS subareas, and the announced Figure 1 is never actually present.

---

### 1. Coverage

**Score: 3**

**Critical observations:** The declared scope is a "comprehensive survey" of 3DGS spanning concepts, history, methods, challenges, and applications. The survey does touch most top-level categories, and the efficiency/compression subsection is genuinely well populated (CompGS, LightGaussian, PUP 3D-GS, SpeedySplat, OMG) with mechanism-level description rather than mere naming. Geometry/surface extraction is likewise reasonably covered (2DGS, TRIPS, GOF, SuGaR). But several major areas required by the scope are either absent or represented only by a token mention.

**Evidence:**
- **Dynamic scenes** — a headline subsection (§4.4) — is supported by essentially two concrete systems (AT-GS and HUGS) plus generic discussion of temporal regularization. The dominant paradigm in dynamic 3DGS (deformation-field / 4D canonical-Gaussian formulations) is never described; the survey instead frames the field as "per-frame optimization vs. global model," which misrepresents the shape of the subfield.
- **SLAM / robotics and autonomous driving** appear only as a parenthetical in the timeline ("integrating with SLAM systems 31") and are never developed, despite being among the largest application clusters.
- **Anti-aliasing / scale handling** is a one-line timeline entry (Mip-Splatting) and is not revisited in §4, even though §4.1 makes a substantive (and questionable) claim about inherent aliasing robustness.
- **Sparse-view / pose-free / feed-forward reconstruction** is reduced to a single blog-sourced bullet about "one from ADSABS reference."
- **Semantics and relighting** are mentioned (SpectralGaussians, 3iGS, HUGS-urban) but not developed beyond a sentence or two each.
- §4.6's "Scientific Visualization and Medical Imaging" explicitly concedes it is "not a focus of current literature" — i.e., an announced application area with no reviewed work at all.

The result is a survey whose section headings promise comprehensiveness while several sections rest on one or two exemplars, which matches "noticeably uneven, shallow, or incomplete."

---

### 2. Relevance

**Score: 3**

**Critical observations:** Most content is on-topic and the background (§2) is largely justified — Westover/EWA splatting and NeRF/Instant-NGP context are needed to understand the contribution of 3DGS. However, a non-trivial fraction of the applications and future-directions material is generic, anecdotal, or speculative rather than a review of literature, and it substitutes for domain-specific analysis.

**Evidence:**
- The film/media bullet speculates about a movie's VFX from a blog headline: "The Superman reference 106 hints that Gaussian splats were used to create a 'Kryptonian' volumetric effect - perhaps leveraging the volumetric nature to portray a hologram or ghost-like projection." This is invention, not review.
- The medical/scientific visualization bullet is admittedly speculative ("There is potential cross-pollination back … While not a focus of current literature"), occupying space without reviewing anything.
- The "Privacy and Ethics" bullet is generic commentary that could attach to any capture technology and is not connected to any 3DGS-specific work.
- §4.5's "Image-Based Rendering Hybrid" bullet openly states the method has no established name ("IBR-GS (not a formal name …)") and that the author is unsure of the authors ("possibly by Li et al."), then describes the mechanism conjecturally ("The paper mentioned … used an image-based proxy").
- Conversely, background on surfels/EWA and the tiled rasterizer is appropriately motivated and should not be penalized.

Overall alignment is real but diluted by conjectural and generic passages, consistent with a 3.

---

### 3. Structure

**Score: 3**

**Critical observations:** The macro-organization is defensible and thematic rather than paper-by-paper: efficiency, geometry, dynamics, appearance, applications, challenges. Dependencies are mostly respected (splatting and radiance-field basics precede the 3DGS formalism). Several structural defects prevent a higher score.

**Evidence:**
- **Substantial redundancy:** §3 (timeline) already summarizes CompGS, LightGaussian, 2DGS, TRIPS, SuGaR, GOF, Spec-Gaussian, PUP 3D-GS, SpeedySplat, AT-GS with the same numbers later repeated in §4. The timeline therefore functions as a duplicate methods section rather than a distinct historical framing.
- **Missing visual element:** §4.1 states "Figure 1 below (from their paper's results) compares 3DGS to prior explicit radiance field methods," and a full caption follows, but no figure exists anywhere in the document. The caption's content (fps, training time, PSNR per method) is thus asserted without the referenced artifact, and every citation inside it is the placeholder `[40 + 100×0]`.
- **Local incoherence:** the "Representation" and "Visibility and Rendering" paragraphs of §4.1 collapse into unreadable symbol soup mid-paragraph, breaking the conceptual development precisely where the formalism should be established.
- **List dominance:** §4.2–§4.6 and §5 are almost entirely bullet enumerations of individual works; transitions between bullets are largely absent, though each subsection does close with a short integrative paragraph.
- Section 4.5 mixes formality registers (bolded bullets vs. plain bullets vs. prose paragraphs) with no evident purpose.

The outline is reasonable and the thematic grouping is meaningful, but the execution has abrupt transitions, duplication, and an undelivered figure — a moderate score.

---

### 4. Synthesis

**Score: 3**

**Critical observations:** The survey is not a pure enumeration: it repeatedly contrasts approaches along the explicit/implicit and volume/surface axes, and several subsections end with genuine integrative statements. However, the synthesis stays qualitative and local; there is no comparative table, no taxonomy diagram, no unified design space, and no cross-method quantitative reconciliation, even though the survey itself reports numbers that would enable one.

**Evidence of genuine synthesis:**
- "While GOF finds surfaces implicitly, SuGaR explicitly reshapes the Gaussians to lie on one" — a real methodological contrast between two competing routes to the same goal.
- The TRIPS discussion identifies a concrete trade-off: "combines explicit and implicit … at the cost of some added complexity," including the risk of reintroducing neural rendering artifacts.
- The 2DGS bullet articulates the cost of the surfel assumption ("might struggle with truly volumetric effects … but most real scenes are largely opaque surfaces").
- §4.3's closing paragraph derives a trend ("enforcing or extracting geometric correctness") and connects it to downstream needs (collision geometry, VR stereo consistency).

**Limitations:**
- The efficiency subsection reports five methods with compression ratios and fps (40–50×, 15×, 90% pruning/3.56×, 6.7×/10.6×, ~50%/600+ fps) but never places them on a common axis, never notes that these numbers come from different scenes/hardware, and never asks whether pruning and quantization compose. The comparative opportunity is created and then dropped.
- §5 explicitly acknowledges the gap it fails to fill: "a rigorous comparison of quality vs. speed vs. memory across methods is needed" — the survey identifies the missing synthesis rather than performing it.
- Categories (efficiency / geometry / dynamics / appearance) are sensible but coarse and are essentially section headings rather than an analyzed taxonomy; no distinctions are drawn *within* categories (e.g., importance-score pruning vs. merge-based minimization are described sequentially but not contrasted).

This is "goes beyond simple description in places, but synthesis is uneven or relatively shallow."

---

### 5. Accuracy & Evidence

**Score: 2**

**Critical observations:** Multiple substantive claims are internally inconsistent, mathematically wrong as written, or explicitly conjectural while being presented in the register of reviewed fact. These are not isolated slips; they affect the core technical description and several application claims.

**Specific problems identifiable from the survey itself:**
- **Incorrect compositing formula:** "the final color $\S_{C(u,v)}\S$ is $\S\sum(1-\alpha_i(p))\S$, which is equivalent to the standard volume compositing formula." As written this is not the alpha-compositing equation (no color term, no transmittance product over preceding splats), and it contradicts the survey's own earlier statement that contributions are $\alpha_i(p)c_i(p)$ blended back-to-front. A garbled rendering fragment (`\prod{j}{behind}`) appears nearby but never resolves into a correct expression.
- **Internal numerical inconsistency in GOF:** the level set is first given as "$\tau(x) = 0.59$" and then explained as "where along each camera ray the accumulated opacity is 50%." These are different thresholds presented as the same definition.
- **Self-contradiction on aliasing:** §4.1 claims "3DGS naturally supports continuous level-of-detail … avoiding blocky aliasing … this property … is inherent to the Gaussian representation," while §3 states Mip-Splatting was needed to "handle aliasing in zoom-outs." The survey does not reconcile these.
- **Overstated independence claim:** "render time is largely independent of scene depth/complexity" is immediately qualified by "(it depends on number of Gaussians and footprint sizes)," which is precisely scene complexity; the framing overstates the result.
- **Conjecture presented as review:** "Another approach, by Perez-Bellitero et al. (likely the HumanGaussian reference), used 3DGS … ~1.5 dB PSNR improvement" — the parenthetical shows the author is guessing the identity of the work while reporting a specific quantitative result. Reference 94 is titled "Human Gaussian Splatting: Real-time Rendering of Animatable…", not HumanGaussian, so the survey's own bibliography contradicts its guess.
- **Unsupported application claims:** the Superman/VFX passage, the Mozilla Hubs claim, and the ".NRD / .SPZ" Nvidia format claim are asserted without any described evidence; §4.2 additionally writes ".gs or .spx" and then ".SPZ," an internal inconsistency in the format naming.
- **Attribution inconsistencies visible internally:** SuGaR is attributed in text and in the bullet bibliography to "Eisemann et al.," while reference 25 links to `Guedon_SuGaR_...CVPR_2024_paper.pdf` and reference 85 to `imagine.enpc.fr/~guedona/sugar/`. Similarly, both PUP 3D-GS and SpeedySplat are attributed to "Hanson et al." in the bibliography without differentiation.
- **Date inconsistency:** "A 2023 paper on View-Dependent Uncertainty Estimation for 3DGS" is cited as reference 98, whose listed identifier is arXiv:2504.07370 (2025).
- **Unverifiable-from-survey specifics stated confidently:** "2DGS … start with an initial mesh or depth map to place these surfels"; "each disk … only emits radiance in the half-space of the surface normal"; "The renderer also performs early depth testing." None is supported by any described evidence in the survey.
- **Placeholder evidence:** the entire quantitative comparison in §4.1 (PSNR 25.2 / 93 fps vs. Plenoxels 21.9 / 8 fps vs. Mip-NeRF360 24.3 / 0.07 fps) is sourced to `[40 + look 00]`, i.e., no usable evidence pointer at all.

Some claims are appropriately hedged and much of the qualitative mechanism description is plausible and coherent, which keeps this above 1, but the density of weakly supported and internally contradictory statements is squarely a 2.

---

### 6. Citation Integrity

**Score: 1**

**Critical observations:** The citation system is structurally broken. In-text markers are bare integers reaching 112, but there is no numbered reference list: the bibliography begins with ~14 unnumbered bullet entries and then transitions into what appear to be pasted search-result snippets carrying scattered number clusters. Numerous in-text numbers have no locatable entry, several works are duplicated across multiple entries, and some numbers demonstrably point to the wrong work.

**Concrete evidence:**
- **Missing entries:** citation 3 (Westover 1990 splatting), 6, 7 (point-rendering limitations), 8, 9 (SH color / empty-space culling), 43, 44, 51 have no corresponding bibliography entry that can be identified.
- **Demonstrable mismatches:** the cluster "11 12 40 45 46 111" maps to arXiv:2509.13938 (the 2025 PDE paper). Yet 12 is used for original 3DGS density control, 44 for gradient-descent training of the 2023 method, and 45–46 for "Kerbl et al. reported that their interleaved strategy … was crucial." A 2025 PDE-optimization preprint cannot be the source for those 2023 claims as presented.
- **Cross-topic reuse:** 97 is listed as "3iGS: Factorised Tensorial Illumination" but is used in §4.4 to support AT-GS's "curvature consistency" temporal loss ("91 97").
- **Wrong-work mapping:** 109 is used in text for GALA3D, but entry 109 is "Spotlight: Unconstrained Text-to-3D Scene Generation … Panoramic Gaussian Splatting"; GALA3D is separately listed under 35, which is itself used as a GSGEN citation.
- **Phantom reference:** 112 is invoked for "the Bridging 3D Gaussian and Mesh paper hint from huggingface list," but entry 112 is the Hugging Face page for 2D Gaussian Splatting. The survey cites a paper it identifies only as a "hint" from a listing.
- **Heavy duplication:** LightGaussian appears at least four times (17; 18/56; 57; 58); 2DGS at least four times (19/20/72/74/75; 73/112; 76/77; and the unnumbered bullet); GOF three times (28; 29/82; 84); SuGaR three times (25/86; 85; unnumbered bullet); HUGS twice plus a separate urban-HUGS entry.
- **Placeholder citations:** `[40 + lock 00]`, `[40 + look 00]`, `[40 + 100×0]` recur throughout §4.1 in place of references for every quantitative claim.
- **Corrupted identifier:** reference 26's OpenReview URL contains injected text (`tref=9%5Dthe%20profile%20sih%20xiAG5GAN%20Qi70SB…`), rendering the identifier unusable.
- **Non-source citations:** 107 is a YouTube video ("Titanic Digital Twin + Wild Gaussian Splatting + Smart Wind Farms") used to support a claim about single-image 3D reconstruction; 100/101, 104–106 are blog posts used to support technical and industrial claims.
- **Acknowledged guessing:** "likely the HumanGaussian reference," "possibly by Li et al.," "noted in semantic scholar list" are explicit statements that the cited work has not been identified.

This is pervasive, systematic citation failure rather than uneven practice, warranting the lowest band.

---

### 7. Writing Quality & Editorial Consistency

**Score: 2**

**Critical observations:** Much of the narrative prose is fluent and readable, but the document is visibly mechanically assembled and poorly edited, with corrupted mathematics in the most technical passages, unresolved placeholders, a promised-but-absent figure, and frequent terminological and typographic inconsistencies. Several of these impair interpretation, not merely polish.

**Evidence:**
- **Unreadable technical content:** §2's NeRF input notation appears as `$\mathbb{S}(\backslash \mathfrak{t}\mathfrak{t}\mathfrak{a}\mathfrak{t}\mathfrak{a},\mathfrak{t}\mathfrak{p}\mathfrak{h})\mathbb{S}$`; the Gaussian density definition is a broken escape sequence; §4.1's "Representation" paragraph degenerates into `\(\) \mathsf{c}_{-}i\mathsf{N}\mathsf{u}_{-}i …\(\)` for dozens of tokens. A reader cannot recover the formalism the survey claims to teach.
- **Placeholder artifacts in body text:** `[40 + lock 00]`, `[40 + look 00]`, `$-6.7x$` and `$-10.6x$` (negative signs on speedup factors), "40 - 50×" split across a bullet break.
- **Typos and wrong words:** "Applications Across Sulffields" (section heading), "resturizes" (for rasterizes), "SuGaRt," "surfers" (for surfels), "NeurlPS," "prune-and-fixture scheme," "a small MLPer Gaussian," "Gaussian splitting models" (for splatting), "exploitable model."
- **Terminological drift:** AT-GS / ATGS / AT- GS; HUGS / HuGS / "Human Gaussian Splats" / "Human Gaussian Splatting"; Mip-Splatting / MipSplat; 3DGS / GS; SpeedySplat / Speedy-Splat; ".gs / .spx / .SPZ / .NRD."
- **Register inconsistency:** academic exposition alternates with colloquialisms — "wow-factor," "hack in complex reflections cheaply," "aren't pulling their weight," "astounding 600+ fps," "the pieces … are falling into place" — and with rhetorical questions ("how lightweight can a 3DGS model get while still looking good?").
- **Formatting instability:** bullets are sometimes rendered as bold-headed items, sometimes as plain hyphens, and sometimes a stray "-" begins a continuation line mid-sentence (e.g., "- e.g. many Gaussians on a flat wall…"), producing fragmented paragraphs.
- **Undiscussed/absent numbered element:** Figure 1 is announced and captioned but never supplied; no other figure or table exists despite the survey's comparative claims.

Because the defects are frequent and, in the formalism sections, genuinely obstruct understanding — while the surrounding prose remains largely followable — this sits at 2 rather than 1.