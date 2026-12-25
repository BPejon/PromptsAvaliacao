**Evaluation model:** Claude (Anthropic)

## Step 1: JSON Scores

```json
{
  "coverage": 3,
  "relevance": 3,
  "structure": 3,
  "synthesis": 2,
  "accuracy_evidence": 2,
  "citation_integrity": 1,
  "writing_quality_consistency": 3
}
```

## Step 2: Evaluation Notes

### Overall Assessment

The survey spans a broad range of 3D Gaussian Splatting (3DGS) topics under a readable top-level outline, including initialization, compression, anti-aliasing, dynamic scenes, SLAM and applications. However, its treatment is largely shallow and repetitive, with no tables, figures, developed taxonomy or systematic comparison. Its most serious problem is widespread misattribution: many named methods are cited to references whose titles clearly belong to different work, which undermines the reliability of the survey as a guide to the literature.

---

### 1. Coverage: 3

**Critical observations**
- Most expected themes appear: initialization, densification, memory reduction, level of detail for large scenes, popping and aliasing, specular appearance, dynamic scenes, SLAM and hybrid methods.
- The core 3DGS pipeline is never properly explained, despite the "Principles and Mathematical Foundations" framing. Section 2.1 gives only the basic Gaussian function. There is no real treatment of covariance factorization, alpha compositing, tile-based rasterization, spherical-harmonic color, the training loss or clone/split densification.
- Several important directions are only name-checked. These include surface and mesh reconstruction, editing, text-to-3D generation, human avatars, autonomous driving and feed-forward reconstruction.

**Evidence**
- SuGaR [76] appears only in passing in Section 7.5, in connection with evaluation metrics.
- Text-to-3D [81] receives about one sentence in Section 8.
- GS-LRM [66] receives one sentence in Section 6.1.
- Meanwhile, memory, initialization and popping are revisited many times.

### 2. Relevance: 3

**Critical observations**
- Most sections nominally serve the stated scope of principles, techniques and applications.
- Several application passages are speculative or generic, with little 3DGS-specific evidence.
- Nearly every subsection ends with a broad statement about future potential that adds little.

**Evidence**
- Section 4.4 relies substantially on Gaussian Process Morphable Models [56], multi-fidelity shape modeling [57] and a Gaussian mixture Markov random field for CT [58]. The survey never shows how these relate to Gaussian *splatting*; sharing the word "Gaussian" is not a sufficient link.
- Section 4.5 discusses forestry, habitat mapping and climate studies without presenting any 3DGS study that evaluates these uses.

### 3. Structure: 3

**Critical observations**
- The progression from foundations to techniques, applications, optimization, challenges, evaluation and future work is sensible.
- The boundaries between Sections 2, 3, 5 and 6 are weak. The same material on initialization, memory, hierarchical level of detail, popping and dynamic modeling recurs across them.
- Subsections follow a rigid template of introduction, sequence of methods, "despite these advances" and "in conclusion."
- Some transitions are confused.

**Evidence**
- Section 3.2 opens a passage with "Following the examination of dynamic scenes," although dynamic scenes are first treated in Section 3.3. The same subsection later defers dynamic scene management to "subsequent sections."
- Section 6.4 repeatedly points to material "discussed previously" or "discussed thereafter," which reads as stitched connective text rather than real dependency.

### 4. Synthesis: 2

**Critical observations**
- Methods are grouped loosely by topic but mostly described one after another.
- Trade-offs such as speed versus quality or memory versus fidelity are stated repeatedly but rarely analyzed. The survey does not say which method families make which trade, under what conditions or at what cost.
- There is no comparative table, design space or taxonomy that organizes the literature.
- Research gaps are usually generic ("integrate machine learning," "develop hybrid approaches") and not derived from the reviewed work.

**Evidence**
- Section 7.2, "Benchmarking Against Contemporary Methods," announces a structured comparison using benchmark studies, but reports no datasets, quality scores, memory figures or training times.
- Section 7.1 gives isolated frame rates (30 FPS or more, and 82 FPS) without comparable hardware, resolution or scene settings.

### 5. Accuracy & Evidence: 2

**Critical observations**
- Strong claims often lack any supporting comparison.
- Distinct concepts are sometimes blurred.
- Several method descriptions are attached to the wrong work or are unclear.

**Evidence**
- Section 4.4 states that 3DGS "significantly outpaces traditional imaging techniques" in diagnostics and surgical planning. No diagnostic or clinical comparison is presented.
- Spherical Gaussians used for appearance and lighting (PhySG) are discussed alongside 3D Gaussian primitives without a clear distinction.
- Section 6.2 implies that Mini-Splatting exhibits over-reconstruction and blurring. The wording does not make clear whether the method causes these problems or addresses them.
- Section 5.2 says GaussianImage "capitalizes on the rapid rendering capabilities of INRs," while the cited title describes a 2D Gaussian Splatting representation. The relationship to implicit neural representations is not explained.
- Section 4.2 refers to "employing Gaussian noise distributions to enhance 3D Gaussian Splatting" and cites a projection error analysis [15]. The claim is unclear and not evidently connected to that title.
- Section 7.3 says 3DGS gives "more consistent framerates and visual quality" than traditional methods, with no measurements.

### 6. Citation Integrity: 1

**Critical observations**
- Mismatches between named methods and reference titles are frequent and spread across most major sections. They can be established from the survey's own reference list.
- The reference list contains only numbers and titles, with no authors, venues, years or identifiers.

**Evidence (representative, not exhaustive)**

| Text attributes | Cited reference title | Problem |
|---|---|---|
| Spec-Gaussian, PhySG (3.4, 6.2) | [13] *HUGS: Human Gaussian Splats* | [11] and [25] are the matching entries |
| SplaTAM (4.1) | [35] *Gaussian Splatting SLAM* | Named method does not match |
| GPS-Gaussian (5.2) | [35] | [51] is the matching entry |
| Analytic-Splatting (5.2) | [16] *Gaussian Splatting in Style* | [24] is the matching entry |
| GaussianDreamer (5.2) | [48] GaussianEditor | [52] is the matching entry |
| GaussianFormer (5.2) | [3] a survey paper | Title does not correspond |
| Spacetime Gaussian Feature Splatting (5.4) | [62] *Robust Gaussian Splatting* | [38] is the matching entry |
| RadSplat (4.5) | [59] GS-IR | [45] is the matching entry |
| VR-GS (3.5) | [47] GSDF | [22] is the matching entry |
| GauStudio (6.5) | [69] CoARF | [23] is the matching entry |
| LightGaussian (6.3) | [54] *Gaussian Splatting LK* | Title does not correspond |
| FlashGS (4.3) | [55] BRDF texture generation | [21] is the matching entry |
| Gaussian Cubes (7.2) | [71] EAGLES | Title does not correspond |

- Other citations appear topically doubtful from their titles. These include [34] (anti-aliasing) for reinforcement learning, [44] (deferred reflection) for standardized evaluation metrics, and [73] (X-ray view synthesis) for SLAM sensor fusion.
- Section 4.1 contains a duplicated citation, "[35; 35]."
- Section 6.4 mentions "work by Lin et al.," which cannot be checked against the author-less reference list.

### 7. Writing Quality & Editorial Consistency: 3

**Critical observations**
- The prose is generally grammatical and understandable.
- It is often inflated and formulaic, with frequent phrases such as "pivotal," "transformative," "paving the way" and "in conclusion." This obscures the technical content.
- Terminology and capitalization vary.
- There are no figures, tables or displayed equations to relieve dense prose.

**Evidence**
- Awkward phrasing includes "strategies and methodologies that access, optimize, and apply," "Bridging integrative mathematical frameworks to palpable imagery" and "geometric profundity."
- Inconsistent forms include "3DGS" and "3D-GS," "LOD" and "LoD," and "NERFs" for "NeRFs."
- The heading of Section 5.1 reads "Adaptative."

### Priority Revisions

1. Audit every citation against its reference, and complete the bibliographic entries.
2. Add a clear account of the core 3DGS pipeline.
3. Replace repeated narrative with a taxonomy and quantitative comparison tables.
4. Merge the overlapping material in Sections 2, 3, 5 and 6.
5. Cut or substantiate the speculative application claims, especially in Sections 4.4 and 4.5.