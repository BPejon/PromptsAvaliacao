**Evaluation model: Claude Sonnet 4.5 (Anthropic)**

## Step 1: JSON Scores

```json
{
  "coverage": 4,
  "relevance": 4,
  "structure": 4,
  "synthesis": 4,
  "accuracy_evidence": 3,
  "citation_integrity": 4,
  "writing_quality_consistency": 3
}
```

## Step 2: Evaluation Notes

### Overall Assessment

This is a genuinely useful, well-architected survey of a fast-moving field: it moves from radiance-field formalism to the concrete mechanics of splatting/tile-based rasterization and density control, then organizes follow-up work into seven improvement directions and seven application domains, and closes with five quantitative benchmarks and a dataset inventory. Its principal strengths are the principled technical exposition (Sec. 3), the consistently applied two- or three-way taxonomies with explicit trade-off statements, and the cross-task performance tables. Its principal weaknesses are evidential and editorial: several headline claims are stronger than the survey's own tables support (notably the "~50%" ATE improvement and the blanket "clear advantage" of GS-SLAM), the promised rendering superiority is never benchmarked on standard novel-view-synthesis datasets, Sec. 3.2.2 terminates mid-sentence, and dynamic-scene material is duplicated near-verbatim across Sec. 4.5/4.6 and 5.2. Citation practice is dense and largely coherent, with a small number of demonstrable internal mismatches and typos.

---

### 1. Coverage

**Score: 4**

**Critical observations:**
- Relative to the declared scope (principles → directions → applications → benchmarks → open problems), coverage is broad and mostly well-selected: sparse input, memory/compression, photorealism (aliasing/reflection/blur), optimization, augmented properties, hybrid representations, and ray-traced rendering are all treated as distinct directions, and applications span SLAM/manipulation, dynamic scenes, generation/editing, avatars, endoscopy, large-scale scenes, and physics.
- Depth is uneven. Sec. 4.1–4.4 and 5.1–5.3 develop categories with examples and trade-offs, whereas Sec. 4.5 and 4.6 are essentially three paper vignettes each, and Sec. 4.7 discusses only two of the three cited works.
- Surface/mesh reconstruction and inverse rendering — major 3DGS subfields by Dec. 2024 — are not given dedicated treatment; SuGaR [316], Gaussian Opacity Fields [101], GSDF [83], and NeuSG [100] appear only as bundled citations under "additional regularization," and relighting is a single clause in Sec. 4.3.
- A notable gap given the abstract's promise of "comparative analysis of leading 3D GS models... across various benchmark tasks": no novel-view-synthesis benchmark on the standard datasets the survey itself lists (Mip-NeRF 360 [8], Tanks&Temples [270], Deep Blending [272], LLFF [273]) is reported. Sec. 6.2 substitutes Replica rendering by SLAM systems, so the central quality claim of 3DGS is never directly compared against NeRF-family NVS baselines.
- The truncation of Sec. 3.2.2 removes part of the density-control mechanism (the sentence beginning "to prevent unjustified increases in Gaussian density near input" is unfinished), leaving the optimization pipeline incomplete.

**Evidence:** Sec. 4.5 covers language/semantic/spatiotemporal properties via three examples ([87], [90], [93]) while [88], [89], [91], [92] are only listed; Sec. 4.6 likewise covers [96], [94], [107] only. Large blocks such as "[204]–[227]" (generation) and "[191]–[199]" (dynamic scenes) are enumerated without individual discussion. Table 2 lists 37 datasets, but only Replica, D-NeRF, ZJU-MoCap, and EndoNeRF are actually used.

---

### 2. Relevance

**Score: 4**

**Critical observations:**
- Nearly all content advances the stated purpose. Background (Sec. 2) is compact and explicitly instrumental: the implicit/explicit distinction and the ray-marching vs. point-based-rasterization contrast are exactly what is needed to motivate Sec. 3, and the survey defers broader radiance-field surveys to [29]–[33] rather than inflating background.
- Sec. 3 is tightly scoped and technical; Sec. 6 is explicitly tied back to the application taxonomy of Sec. 5 ("we provide a collection of representative datasets in Table 2 according to our analysis in Sec. 5").
- A few motivational openers are generic padding rather than domain-specific review: the avatar section's framing ("Spanning entertainment (gaming, virtual influencers), enterprise (AI agents, virtual meetings), healthcare, and education, they underpin metaverse economies"), the generation/editing preamble citing GANs/DDPM/LDM/ControlNet [200]–[203] as generic context, and the first paragraph of Sec. 5.5, which discusses surgical reconstruction in general terms before any GS-specific content.
- These digressions are localized (roughly one paragraph per application subsection) and do not substantially displace domain-specific analysis.

**Evidence:** Sec. 5.3 opens with "Content generation and editing represent two fundamental and inherently interconnected capabilities in modern AI systems," supported by four generic generative-model citations, before returning to GS-specific taxonomy. Sec. 5.1's opening paragraph restates NeRF's limitations already covered in Sec. 1 and 2.2.

---

### 3. Structure

**Score: 4**

**Critical observations:**
- The macro-organization is conceptually meaningful and progressive: problem formulation → forward rendering → optimization → capability-improving directions → downstream applications → empirical comparison → open problems. Dependencies are respected (e.g., tiles/α-blending are introduced before the aliasing and popping issues in Sec. 4.3/4.7 are discussed), and Fig. 2 provides an explicit roadmap.
- Cross-referencing is used deliberately to build progression rather than repeat: Sec. 5.2 explicitly reuses the Sec. 4.5/4.6 taxonomy; Sec. 5.6 points forward to Sec. 4.1 and Sec. 7; Sec. 4.4 points to "learning physical priors from large-scale data" in Sec. 7.
- Weaknesses: (i) Sec. 3.2.2 ends mid-sentence, producing an abrupt, unmotivated jump into Sec. 4; (ii) the dynamic-scene material is structurally redundant — Yang et al. [94] and [93] are described in nearly identical language in Sec. 4.5, 4.6, and 5.2; (iii) the subsection template (motivation → 2–3 categories → "challenges remain" paragraph) is applied mechanically across ~12 subsections; (iv) the benchmark template is inconsistently executed — Sec. 6.1, 6.3, 6.5 include a "Result" analysis while Sec. 6.2 and 6.4 present tables with no interpretive text at all.
- Visual/tabular placement is appropriate: Fig. 3–5 are introduced exactly where the corresponding concepts are developed, and Table 2 serves a clear orienting function at the start of Sec. 6. No substantive new material appears in the Conclusions.

**Evidence:** Sec. 4.6: "Yang et al. [94] proposed to reconstruct dynamic scenes with deformable 3D Gaussians... learned in a canonical space, coupled with a deformation field (i.e., a spatial MLP)"; Sec. 5.2: "Yang et al. [94] first proposed deformable 3D Gaussians... learned in a canonical space... with an implicit deformation field (implemented as an MLP)." Table 3 (Sec. 6.2) and Table 5 (Sec. 6.4) are never interpreted in the prose.

---

### 4. Synthesis

**Score: 4**

**Critical observations:**
- The survey consistently imposes distinctions that reflect real structure in the literature rather than arbitrary buckets: regularization-based vs. prior/generalization-based sparse-input methods; reducing Gaussian count vs. compressing Gaussian attributes (with the explicit note that "these directions are not mutually exclusive"); deformation-field hybrids vs. natively spatiotemporal Gaussians; optimization-based vs. reconstruction-based vs. direct-3D generation; 2D-editor-driven vs. property-driven editing; divide-and-conquer training vs. LoD rendering for large scenes.
- Trade-offs and gaps are articulated, not merely listed: "The fundamental trade-off lies between overfitting to available views and using learned priors for generalization"; the observation that pixel-aligned feed-forward Gaussians are "distributed nearly evenly in the space" and therefore mis-allocate capacity; the recurring structural insight that the unordered nature of Gaussians impedes indexing, feature aggregation for downstream decision-making, and volumetric/internal-structure modeling (Sec. 5.1, 5.3, 7).
- The benchmark section adds comparative value beyond description by contrasting GS and non-GS families across four task types and reporting resource cost (FPS/memory) alongside fidelity in Table 6.
- Limits on synthesis: several categories are illustrated by one or two paper summaries rather than contrasted (Sec. 4.5, 4.6, 5.5); there is no method-level comparison table (attributes, assumptions, cost) — the tables are performance numbers and dataset lists only; and the most interesting tension exposed by the survey's own data (Gaussian-SLAM is worst in localization, Table 1, yet best in rendering PSNR, Table 3) is never analyzed. Future directions such as "integrating adaptive physics engines capable of multi-object and multi-material interactions" are asserted rather than derived from a specific demonstrated failure.

**Evidence:** Sec. 6.1 attributes SplaTAM's gain to "the dense and accurate 3D Gaussians reconstructed for scenes, which can handle the noise of real sensors" — an interpretation offered without ablation or controlled evidence. Sec. 6.2 presents the localization/rendering inversion in Table 3 without comment.

---

### 5. Accuracy & Evidence

**Score: 3**

**Critical observations:**
- Most technical exposition is careful and internally consistent (Eqs. 4–8, the SH/opacity distinction from density-based NeRF, the quaternion+scale parameterization rationale, the tile/depth key packing idea), and several reported numbers check out exactly: D-3DGS 39.51 − FFDNeRF 32.68 = 6.83 dB; EndoGaussian 195.09/0.87 ≈ 224×; 2 GB/20 GB = 10%.
- **Arithmetic overstatement:** Sec. 6.1 claims SplaTAM "achieves a trajectory error improvement of ~50%, decreasing it from 0.52 cm to 0.36 cm." The stated values correspond to ~31%, not ~50%.
- **Conclusion contradicted by the survey's own table:** "the recent 3D Gaussians based localization algorithms have a clear advantage over existing NeRF based dense visual SLAM." Table 1 shows Gaussian-SLAM at 3.27 cm average (worse than every non-GS baseline) and GSSLAM at 0.79 cm (worse than Point-SLAM 0.52 and ESLAM 0.63). Only two of four GS methods beat the best baseline; the failures and the GSSLAM Office4 outlier (3.20) are not discussed or qualified.
- **Overstated comparison:** "EndoGaussian [153] outperforms a strong baseline, LerPlane-32k [259], among all metrics" — LPIPS is tied at 0.05 in Table 6, so "all metrics" is not supported; HFGS actually dominates EndoGaussian on all three quality metrics, which the narrative does not acknowledge.
- **Unqualified priority claims:** "This paper is the first and only survey to thoroughly delve into the theoretical background and fundamental principles of 3D GS" sits uneasily with the acknowledgment of four existing surveys [25]–[28] (two of them journal-published in 2024) and a cited SLAM-specific survey [179]; no evidence differentiating the claimed uniqueness is presented.
- **Conclusion exceeds evidence:** "Our in-depth analysis and extensive quantitative studies demonstrate the superiority of 3D GS in practical applications." The numbers are explicitly "primarily sourced from the original papers," not controlled studies; no NVS benchmark is run; and the localization table contains counterexamples.
- **Explanatory gap in a core mechanism:** Sec. 3.1 states "This results in an unsorted list of bytes... By doing so, the sorted list can be directly utilized for rendering" — the sorting operation itself is never described, so the key acceleration step is asserted rather than explained, despite the survey's claim to be uniquely thorough on principles.
- **Ambiguous measurement protocol:** FPS is reported without defining whether it is rendering, tracking, or end-to-end throughput (769 FPS for GSSLAM in Table 3; Table 6's caption "FPS and GPU usage for training (Mem.) are measured using one 4090 GPU [153]" simultaneously claims measurement and attribution to another paper). Cross-method FPS comparison is therefore weakly grounded.
- Minor technical/notational slips: "s is the scaling matrix given by diag(s)" conflates the vector $s$ with the matrix $S$ from Eq. 8; the "complex computational graph to obtain the opacity $\alpha_i$" chain actually terminates at the projected opacity $\alpha'$, not the learned $\alpha$. Sec. 4.2's "often by factors of 10–20×" compression is asserted without supporting numbers in the survey (only the title of [56] hints at 15×).

---

### 6. Citation Integrity

**Score: 4**

**Critical observations:**
- Citation density is high and, for the majority of specific attributions, clearly bound to the claim (e.g., "Niedermayr et al. [61] compressed color and Gaussian parameters into compact codebooks" matches the reference title; "GaussianPro [44]... advanced Gaussian densification strategy" matches [44]; author names, method names, and reference entries are overwhelmingly consistent). No duplicate or obviously fabricated entries are detectable: [141] and [142] are genuinely distinct "GaussianEditor" papers with different author lists, and [39]/[40] are distinct EWA works.
- **Demonstrable internal mismatch:** Table 2 attributes the EndoNeRF dataset to **[298]**, which is Tancik et al., *Block-NeRF*; the EndoNeRF paper is **[258]** (Wang et al., *Neural rendering for stereo 3D reconstruction of deformable tissues*), which is what Sec. 6.5 and Table 6 correctly use. The same [298] is correctly used for "Waymo Block-NeRF" in the same table, indicating a copy error.
- **Bibliographic typos/inconsistencies:** Table 5 lists "NeuralBody [292] [CVPR32]" (an impossible year); Table 4 lists "TiNeuVox-B [302] (ISCA22)" while the reference is SIGGRAPH Asia; Table 4 lists 3D GS as "(TOC23)" although [10] is ACM TOG; Table 6 labels HFGS as "(BMVC24)" while [155] is an arXiv preprint; [44] and [225] are labeled "Proc. ACM Int. Conf. Mach. Learn." (ICML is not an ACM proceedings). Table 2's "SPI-NeRF [284]" vs. the reference's "Spin-NeRF" and "CityNeRF [297]" vs. the reference's "BungeeNeRF" are name-level inconsistencies (the latter plausibly the same work under an earlier title, but this is not explained).
- **Uneven attribution granularity:** very large undifferentiated ranges ("[204]–[227]", "[191]–[199]", "[111]–[117], [123], [124], [177]–[182]") mean many references are never individually associated with a specific claim. This is acceptable for group-level statements but leaves the analytic assertions attached to them (e.g., "falter in low-texture or motion-degraded environments") without traceable support.
- **Unclear sourcing of a figure's data:** Fig. 1's caption states "The set of statistics is sourced from # Papers and # GitHub Stars," which names no actual source, leaving the survey's motivating trend statistic unverifiable from the document.
- Foundational works [1]–[3] are dated 2023 (the reprint anthology) rather than their original publication years, which is bibliographically misleading in a historical framing paragraph but not an inconsistency with the reference list.

---

### 7. Writing Quality & Editorial Consistency

**Score: 3**

**Critical observations:**
- The prose is generally fluent and readable, terminology is mostly defined at first use (splatting, tiles, densification/pruning, ATE, LPIPS*), and all six figures and six tables are referenced in the text with informative captions.
- **Unfinished text:** Sec. 3.2.2 ends mid-sentence — "In addition, to prevent unjustified increases in Gaussian density near input" — an outright editorial defect in a core technical section.
- **Duplicated content:** the descriptions of [93] and [94] recur near-verbatim across Sec. 4.5, 4.6, and 5.2, giving parts of the survey a mechanically assembled feel.
- **Recurrent grammatical lapses:** "SfM... is error-prone and struggle with complex scenes"; "HAC [62] predicted... and then devise an adaptive quantization module"; "integrating extra input modalities like LiDAR can further enhanced"; "maintain an uniform read sequence"; "Despite impressive, the properties of 3D Gaussian..."; "As impressive as those follow-ups work on 3D GS are"; "Yang et al. [93] conceptualized spacetime... and approximates."
- **Register inconsistency:** a promotional lexicon ("game-changer," "quantum leap," "plethora," "transformative force," "tip of the iceberg," "underpin metaverse economies") is interleaved with precise technical exposition; "transformative/revolutionize" recurs across abstract, intro, Sec. 5, and conclusions.
- **Formatting/notation inconsistency:** math markup artifacts such as `c*{n}` and `\alpha*{n}^{\prime}` and escaped underscores appear in Sec. 3.1–3.2; Tables 1/3/4 use "(CVPR24)" while Tables 5/6 use "[CVPR24]"; Table 2 has malformed cells ("3D Object 6,000", "3D Object 800K+"); Table 1's caption promises red/blue/green ranking marks that are not recoverable in the rendered table, weakening the intended comparison; the text alternates between "3D GS," "3DGS," and "GS," and between "Gaussian Pancake" (text) and "Gaussian pancakes" (reference [157]).
- **Template inconsistency in Sec. 6:** the Dataset/Algorithms/Metric/Result structure is followed in 6.1, 6.3, 6.5 but truncated in 6.2 and 6.4, where tables are left entirely undiscussed.
- Taken together these are more than isolated lapses, but they do not seriously impair comprehension, so the score sits at "understandable with noticeable inconsistencies" rather than lower.