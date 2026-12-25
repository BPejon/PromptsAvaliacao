**Model:** OpenAI ChatGPT (exact model identifier unavailable)

## Results

### Step 1: JSON Scores

```json
{
  "coverage": 3,
  "relevance": 3,
  "structure": 2,
  "synthesis": 2,
  "accuracy_evidence": 2,
  "citation_integrity": 1,
  "writing_quality_consistency": 3
}
```

### Step 2: Evaluation Notes

The survey addresses a broad range of 3D Gaussian splatting topics, including dynamic scenes, compression, scalability, and applications. Its usefulness as a comprehensive technical survey is reduced by shallow treatment of foundational rendering and evaluation methods, repeated discussions, and limited comparison between approaches. Numerous internally demonstrable citation mismatches and unsupported application claims also make the evidence difficult to trust.

#### 1. Coverage — 3/5

- **Critical observations:** The survey covers many relevant developments, but coverage is uneven. Core mechanisms and comparative evaluation receive less explanation than the breadth of the title promises.
- **Evidence:** Sections discuss initialization, dynamic deformation, level of detail, compression, and robotics. However, the rendering discussion does not adequately explain opacity compositing, visibility ordering, appearance parameters, or the training loss. Section 7 names FPS but does not meaningfully develop standard image-quality or geometric metrics.

#### 2. Relevance — 3/5

- **Critical observations:** Most sections relate to 3DGS, but repeated generic discussion and some weakly connected applications dilute the review.
- **Evidence:** The medical section treats Gaussian process morphable models and a Gaussian mixture CT reconstruction model as part of the 3DGS discussion without establishing that they use Gaussian splatting. Many subsections also repeat broad predictions about future machine-learning integration instead of reviewing domain-specific work.

#### 3. Structure — 2/5

- **Critical observations:** The high-level progression from principles to applications and evaluation is sensible, but extensive overlap and repetitive subsection templates weaken the organization.
- **Evidence:** Memory optimization appears repeatedly in Sections 2.5, 3.2, 5.1, and 6.3, often with the same examples. Numerous subsections end with similar generic future-direction paragraphs, while related discussions are scattered rather than built into a cumulative argument.

#### 4. Synthesis — 2/5

- **Critical observations:** The survey identifies useful themes and occasional trade-offs, but it largely describes methods independently rather than comparing their assumptions, mechanisms, results, or limitations.
- **Evidence:** Sections on dynamic scenes name deformation fields, spacetime Gaussians, and 4D-GS, but do not systematically contrast their input requirements or temporal representations. Section 7.2 promises benchmark-based comparison with alternatives yet provides little comparable empirical evidence.

#### 5. Accuracy & Evidence — 2/5

- **Critical observations:** Many broad claims are more certain than the evidence presented warrants, and some technical descriptions are unclear or internally problematic.
- **Evidence:** Section 2.1 describes ellipsoidal forms as an extension of anisotropic Gaussian models, without explaining a distinction between them. The medical section claims improved diagnostic accuracy and that 3DGS “significantly outpaces” traditional imaging, but presents no diagnostic comparison. The environmental section moves from rendering dynamic scenes to simulating ecological interventions without evidence establishing that capability. The reported 900+ FPS result lacks experimental context for comparison.

#### 6. Citation Integrity — 1/5

- **Critical observations:** Citation mismatches are systematic and materially impair the reader’s ability to trace claims. These issues are identifiable from the survey’s own reference list, without external verification.
- **Evidence:** Spec-Gaussian is repeatedly attributed to **[13]**, but [13] is *HUGS*; Spec-Gaussian is [11]. Analytic-Splatting is attributed to **[16]** in Section 5.2, while the bibliography lists it as [24]. VR-GS is attributed to **[47]**, listed as *GSDF*, rather than [22]. GauStudio is attributed to **[69]**, listed as *CoARF*, rather than [23]. Section 4.3 attributes FlashGS to **[55]**, whose listed title concerns BRDF textures; FlashGS is [21]. Section 4.1 also contains the duplicated citation **[35; 35]**.

#### 7. Writing Quality & Editorial Consistency — 3/5

- **Critical observations:** The prose is generally understandable, but frequent repetition, inflated language, and inconsistent presentation make it less concise and precise than a professional survey should be.
- **Evidence:** Formulaic openings and conclusions recur throughout, alongside phrases such as “herald unprecedented real-time visual experiences.” The heading “Adaptative” is a typo, and awkward wording such as “geometric profundity” obscures the intended technical meaning.