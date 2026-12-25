**Evaluation model:** OpenAI ChatGPT (exact model identifier unavailable)

## Results

### Step 1: JSON Scores

```json
{
  "coverage": 3,
  "relevance": 4,
  "structure": 3,
  "synthesis": 3,
  "accuracy_evidence": 2,
  "citation_integrity": 1,
  "writing_quality_consistency": 2
}
```

### Step 2: Evaluation Notes

The survey covers a broad range of topics relevant to its declared scope, from the original 3DGS pipeline to compression, geometry, dynamic scenes, appearance, and applications. Its thematic organization and occasional discussions of trade-offs are useful, but the review is uneven and often proceeds method by method. Corrupted technical notation, overconfident claims, and pervasive citation problems substantially limit its reliability as a comprehensive technical reference.

#### 1. Coverage — **3/5**

- **Critical observations:** Most major areas of the stated scope are represented, including foundational methods and developments through 2025. Coverage is nevertheless uneven: some areas receive several detailed method summaries, while others are briefly asserted or treated largely as future possibilities.
- **Evidence:** Compression and surface reconstruction each receive extended discussion of multiple methods. By contrast, large-scale mapping and SLAM appear mainly as applications or future directions, and the appearance section includes tentative descriptions such as the “IBR-GS” example.

#### 2. Relevance — **4/5**

- **Critical observations:** The substantive discussion generally supports the stated aim of explaining 3DGS, its development, improvements, challenges, and applications. The background on NeRF and earlier splatting is appropriate, though repetition and speculative application examples occasionally dilute the review.
- **Evidence:** Sections on pruning, surface extraction, dynamics, and view-dependent appearance connect methods to limitations of the original approach. The film discussion’s speculation about a “Superman” effect is less clearly tied to analyzed evidence.

#### 3. Structure — **3/5**

- **Critical observations:** The progression from background and history to fundamentals, improvements, applications, and challenges is logical. However, the timeline repeats much of the later review, and long sequences of individual method descriptions weaken progression within sections.
- **Evidence:** The timeline introduces CompGS, 2DGS, GOF, and other methods that are subsequently reviewed again. Section 4.1 refers to “Figure 1” and describes its detailed results, but the supplied survey does not contain the figure itself.

#### 4. Synthesis — **3/5**

- **Critical observations:** The survey offers meaningful thematic groupings and identifies some trade-offs, but comparisons are often qualitative and do not consistently establish common conditions or implications across methods.
- **Evidence:** It distinguishes pruning from rasterizer acceleration, contrasts surface-based 2DGS with volumetric approaches, and notes the computation cost of richer appearance models. Much of the discussion remains a sequence of separate method summaries, with reported speed and compression figures not systematically compared under shared benchmarks.

#### 5. Accuracy & Evidence — **2/5**

- **Critical observations:** Several substantive claims are overstated, inadequately qualified, or inconsistent with other discussion in the survey. Corruption of central equations also prevents readers from evaluating the technical descriptions as presented.
- **Evidence:**
  - Section 4.1 says overlapping Gaussians inherently avoid blocky aliasing when zooming out, while the timeline presents Mip-Splatting as addressing aliasing. The claimed inherent protection is not reconciled with that limitation.
  - The 2DGS discussion says zero-thickness disks “always” appear at the correct depth and that the method avoids multi-view inconsistency; the survey provides no evidence sufficient for those unconditional claims.
  - The rendering section claims runtime is largely independent of scene complexity, then qualifies it as dependent on Gaussian counts and footprints—factors tied to complexity.
  - The compositing formula and Gaussian definitions are badly corrupted; the displayed expression for final color does not adequately express the described compositing operation.

#### 6. Citation Integrity — **1/5**

- **Critical observations:** Citation problems are pervasive, not merely isolated formatting lapses. Identifiers are missing, reused for unrelated claims, or associated with reference-list entries that do not correspond clearly to the cited subject; several foundational performance claims also contain malformed placeholders.
- **Evidence:**
  - The AT-GS discussion cites **97** for temporal consistency, but reference 97 is listed as **3iGS**, an illumination paper.
  - The discussion of hybrid Gaussian–mesh representations cites **112**, while reference 112 is listed with a **2D Gaussian Splatting** paper page.
  - Citations **1**, **2**, and **3** are used prominently but lack clearly numbered matching entries in the supplied list.
  - Strings such as `[40 + look 00]` appear in place of usable citations for training, rendering, and benchmark claims.
  - Reference **98** is described in the text as a 2023 paper, while its listed arXiv identifier is dated 2025.

#### 7. Writing Quality & Editorial Consistency — **2/5**

- **Critical observations:** Much of the prose is understandable, but frequent formatting and notation corruption materially impairs the survey’s technical readability. Inconsistent terminology and incomplete editorial cleanup add to the problem.
- **Evidence:** The Gaussian definition, parameter list, and compositing passage contain broken LaTeX and garbled symbols. Other visible problems include “Applications Across Sulffields,” “resturizes,” “surfers” for surfels, broken timeline bullets, and duplicated or inconsistently formatted reference entries.