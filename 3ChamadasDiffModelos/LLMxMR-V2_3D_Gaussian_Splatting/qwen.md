## Evaluation Model

**Model used for this evaluation: Anthropic Claude (Claude Sonnet 4.5).**

---

## Step 1: JSON Scores

```json
{
  "coverage": 4,
  "relevance": 4,
  "structure": 3,
  "synthesis": 3,
  "accuracy_evidence": 3,
  "citation_integrity": 2,
  "writing_quality_consistency": 2
}
```

---

## Step 2: Evaluation Notes

### Overall Assessment

This survey delivers a genuinely broad and topically well-chosen map of 3D Gaussian Splatting, covering the core representation/rasterization/optimization pipeline, most major extension families (compression, distributed training, anti-aliasing, 4D, editing/generation, sparse-view, geometric priors), and a wide application sweep including very recent 2024–2025 work (SE-GS, Fov-GS, 3D Linear Splatting, K-D tree load balancing). Its principal weaknesses are evidential and editorial rather than conceptual: the bibliography consists overwhelmingly of Chinese blog aggregators (Zhihu, CSDN, Sohu, WeChat, VR陀螺) rather than primary papers — the original 3DGS paper is never referenced at all — and dozens of named methods are attributed to a handful of secondary survey blogs. Several core equations in §3.2 are literally missing, internal inconsistencies exist around depth sorting and single-view vs. epipolar multi-view methods, and generation artifacts ("the provided digest", a KaTeX-checking note, table cells reading "Implicit in text") reveal a mechanically assembled document. Synthesis is present but uneven: a few genuinely analytical passages (memory/PSNR trade-offs, diffusion vs. physics generation paradigms) coexist with long one-sentence-per-method enumerations and repeated treatment of the same methods across overlapping subsections.

---

### 1. Coverage

**Score: 4**

**Critical observations:**
- Relative to the declared scope ("underlying principles, recent advancements, and diverse applications"), essentially the full 3DGS landscape is represented: representation and covariance parameterization, differentiable tile-based rasterization, adaptive density control, compression, distributed scaling, aliasing/view-dependence, dynamic scenes, editing/generation, sparse/few-shot and feed-forward reconstruction, geometric priors, and eight application domains.
- Recent developments are not merely named: §4.1 and §4.2 report concrete quantitative outcomes (27× disk reduction / 1.7× speedup [7]; 62.4% memory reduction [9]; 1.15–1.27× throughput and 22.6–33% peak-memory reduction over Grendel [2]), which is more than enumeration.
- Notable gaps and imbalances prevent a 5. First, the introduction promises "evaluating performance," yet there is no systematic treatment of datasets, benchmarks, or evaluation protocols; PSNR/SSIM/LPIPS and Mip-NeRF360/Tanks&Temples appear only incidentally (§4.2, §5.1), and no cross-method comparison is offered. Second, the introduction explicitly names "medical imaging and scientific data visualization" [3,4,30,36,37] as applications, but no section ever develops them. Third, surface/mesh reconstruction is thin (SuGaR and DN-Splatter only; surfel/2D-Gaussian variants are absent), and semantic/language-embedded fields appear only as a future direction (§6.2) despite GaussianGrouping/SGS-SLAM being mentioned.
- §5.6 (Robotics) is a full subsection with no named system, dataset, or result — purely generic capability claims — which is a clear depth imbalance next to the well-populated SLAM subsection.

**Evidence:** §4.1's three-way taxonomy with reported numbers vs. §5.6's unsupported generalities ("3DGS is poised to revolutionize several core robotic applications, including sophisticated robot navigation, precise object manipulation..."); intro's medical/scientific-visualization promise never fulfilled; no benchmark/metrics subsection anywhere.

---

### 2. Relevance

**Score: 4**

**Critical observations:**
- Nearly all substantive content advances the stated purpose. Background (§2) on explicit representations, SfM/MVS, NeRF volume rendering, and point-based/splatting rendering is legitimately necessary to motivate 3DGS and is explicitly connected back ("3D Gaussian Splatting builds fundamentally upon this splatting paradigm").
- The main relevance inefficiency is duplication rather than off-topic drift: the §2 preamble rehearses, sometimes near-verbatim, the content of §2.1–2.4 (including the identical NeRF transmittance/rendering equations), and the §4, §5, and §6 preambles similarly pre-summarize their subsections. This inflates generic background without adding domain-specific analysis.
- §5.6 (Robotics) is generic speculation about navigation/manipulation/semantics with no 3DGS-specific literature, functioning as filler rather than review.
- Two passages are entirely outside the survey's scholarly frame: "the specific mechanisms ... are not detailed in the provided digest for FDGaussian" (§4.6) and "All expressions in this content have been checked for syntax correctness and parenthesis integrity to ensure compatibility with KaTeX" (§5.7). These are short, so they do not dominate, but they are pure noise.

**Evidence:** NeRF equations $C(r)=\int T(t)\sigma c\,dt$ and $T(t)=e^{-\int\sigma ds}$ appear twice (§2 preamble and §2.3); §2's opening paragraphs on point clouds/meshes/voxels are restated almost sentence-for-sentence in §2.1.

---

### 3. Structure

**Score: 3**

**Critical observations:**
- The top-level progression (Introduction → Background → Core Methodology → Advancements → Applications → Challenges → Conclusion) is logical and appropriate for the scope, and §3 correctly orders representation → rendering → optimization.
- However, the pervasive "preamble that duplicates the subsections" pattern (§2, §4, §5, §6) weakens progressive development: the reader encounters the same claims and equations twice with no added layering. This is a template-driven rather than conceptually layered organization.
- §3.2, the technical heart of the survey, breaks mid-development: the projection equation, the covariance-projection equation, the alpha-blending equation, and the opacity equation are all replaced by empty "\" placeholders, so the narrative refers to formulas that do not exist ("This transformation is calculated using a first-order Taylor series expansion ... The generalized formula for this transformation is: \").
- Tables are front-loaded before concepts are introduced. §4 opens with three large method tables (sparse-view techniques, editing/generation, rendering quality) naming FSGS, MVSplat, GaussianObject, SE-GS, Spec-Gaussian, etc., before any of these are explained; §5 opens with a SLAM systems table before SLAM is defined. These are partially redeemed because the entries are discussed later, but the SLAM table also contains unfinished editorial cells ("(Implicit in text, focus on LiDAR initialization)"), which is not a legitimate summarizing function.
- Category boundaries in §4 are not clean: FreGS/FRegS is developed in §4.3, §4.7, and §4.8 (with the same $\mathcal{L}_f$ equation reproduced twice), SE-GS in §4.6 and §4.8, Fov-GS in §4.3, §4.4, and §4.8 — indicating sections that overlap rather than partition the literature.

**Evidence:** §4 preamble's paragraph on memory/dynamics/editing is a compressed restatement of §4.1–4.8; the progressive frequency regularization case equation appears in both §4 preamble and §4.8; missing equations in §3.2.

---

### 4. Synthesis

**Score: 3**

**Critical observations:**
- Genuine analytical moments exist. §4.1 organizes compression into three meaningful mechanisms (primitive reduction, attribute quantization/codebooks, precision + adaptive SH) and then explicitly analyzes the memory–fidelity trade-off with numbers ("62.4% memory reduction with only a marginal decrease in PSNR ... typically less than 0.3 dB"). §4.4 distinguishes canonical-space-plus-deformation-field approaches from explicit temporal-attribute modeling (Luiten's time-varying center/rotation; Fourier/linear fits; Gaussian-Flow's dual-domain model) — a distinction grounded in the literature. §5.8 contrasts diffusion-based generation with physics-driven generation (PhysGaussian/MPM) and articulates their complementary strengths. §6.1 closes with an explicit accuracy/efficiency/robustness trade-off discussion.
- Against this, large stretches are additive description: "Method X does A [ref]. Method Y does B [ref]." §4.5 lists GaussianEditor, GaussianGrouping, Point'n Move, GSEdit, Gauss-Ctrl, GS-IR, RelightableGaussian, GIR, Gaussian-Shader in sequence with little comparison of their assumptions, supervision, or failure modes; §5.7 does the same for D3GA, SplatArmor, HuGS, HiFi4G, MonoGaussianAvatar, PSAvatar, GPS Gaussian.
- The tables are mostly catalogs, not relational instruments. The "Techniques for Rendering Quality Improvement" table lists technique/description/effect but offers no axis of comparison (cost, supervision, applicable scene type); the SLAM table's "Impact" column contains unquantified superlatives ("Superior performance") rather than comparable evidence. Only the NeRF-vs-3DGS table and the limitations table expose structured contrasts, and the former is qualitative and partly overstated.
- No cross-method quantitative synthesis, no design space, and no derived trend analysis: claims such as "3DLS achieving state-of-the-art fidelity and accuracy ... surpassing the baseline 3DGS" (§5.1) are relayed from a single source rather than established through comparison. The repeated re-description of FreGS/SE-GS/Fov-GS across subsections shows the taxonomy is not doing real partitioning work.

**Evidence:** §4.1's trade-off paragraph (strong) vs. §4.5's method-by-method listing (weak); "Superior performance" as a table cell in the SLAM comparison; identical $\mathcal{L}_f$ formulation reproduced in §4 and §4.8 without additional interpretation.

---

### 5. Accuracy & Evidence

**Score: 3**

**Critical observations (problems identified from the survey's own content):**
- **Missing technical evidence in the core section.** §3.2 announces four formulas and supplies none: the mean-projection equation ("...using the intrinsic camera matrix $K$ and extrinsic camera matrix $W$: \ [10]"), the covariance projection ("The generalized formula for this transformation is: \"), the blending equation ("This is formulated as: \"), and the opacity equation ("can also be modeled as \"). The survey's central technical claims are therefore unsupported within the document.
- **Internal inconsistency on depth ordering.** §3 states Gaussians are "sorted by depth from back to front, ensuring correct occlusion and transparency," while §3.2 hedges: "sorted by depth from back to front, or more efficiently, processed from front to back." The two statements are not reconciled, and the survey never explains which is used or why.
- **Conflation of ray-marching and rasterization.** §3.2 introduces $\alpha_i$ via "the sampling density $\sigma_i$ and the step size along the ray $\delta_i$ [26]" — a NeRF-style ray-integration formulation presented as an alternative opacity model inside a rasterizer that has no ray step size, with no qualification.
- **Single-view vs. multi-view tension.** §4.6 and the sparse-view table describe PixelSplat as reconstructing "from single-view inputs," yet the same paragraph attributes to it "an epipolar transformer structure" associating features across views; SplatterImage is likewise called single-view while it "aggregates predicted Gaussian distributions from different views via warping." These descriptions are internally strained.
- **Apparent duplicate attribution.** FSGS is described as refining Gaussians "by un-pooling existing Gaussians" [4,11], while "Zhu et al." is separately credited with "a Gaussian reverse pooling process to distribute new Gaussians and fill in local details in sparse initial SfM points" [23] (and listed as a distinct row in the table). The survey presents these as separate contributions without distinguishing them.
- **Imprecise/contradictory phrasing.** The Gaussian is written $G(x)=e^{-(x-\mu)^T\Sigma^{-1}(x-\mu)}$ without the conventional $\tfrac12$ factor or normalization; Deformable3DGS is said to work on "monocular multi-view images" (§4.4), which is self-contradictory as written.
- **Strong claims resting on weak presented evidence.** "Rendering speeds 100 times faster than prior state-of-the-art algorithms" for GS-SLAM is supported only by [25,38] (news/blog pages) with no benchmark, dataset, or baseline specified. §5.3 asserts that 3DGS "offers a more comprehensive understanding of the surrounding world, thereby improving safety and efficiency" relative to raw LiDAR [6] — an extrapolation with no supporting result reported. §5.6's entire robotics argument is unsupported by any described system or experiment.
- **Self-contradiction about its own rendering.** §5.7 states "All expressions in this content have been checked for syntax correctness," which is falsified by the empty equations in §3.2.
- **Mild conclusion tension.** The Conclusion claims 3DGS "often surpassing ... NeRF methods in real-time performance and rendering quality," then concedes it "may still lag behind highly specialized NeRF variants" — the second statement is appropriately hedged, but the intro table's blanket "High, often fewer artifacts than NeRF [23]" is stated with more certainty than the survey's own evidence establishes.
- Much of the descriptive content (ADC thresholds, opacity reset every ~3000 iterations, $\lambda=0.2$, cloning vs. splitting by variance, $\sqrt{\text{batch size}}$ scaling in Grendel) is coherent, specific, and plausible, which keeps this at a moderate rather than severe level.

---

### 6. Citation Integrity

**Score: 2**

**Critical observations:**
- **The primary literature is essentially uncited.** The reference list contains no entry for the original 3D Gaussian Splatting paper, nor for NeRF, Instant-NGP, KiloNeRF, Plenoxels, COLMAP, Mip-Splatting, SuGaR, SplaTAM, GS-SLAM, DreamGaussian, GaussianEditor, pixelSplat, or SplatterImage — all of which are discussed by name, often in technical detail. For a survey whose subject is a specific 2023 paper, the absence of that paper from the bibliography is a fundamental integrity failure.
- **Secondary aggregators substitute for sources.** Roughly 29 of 39 entries are Zhihu/CSDN/Sohu/WeChat/paperreading.club/reshot.ai/VR陀螺 pages (e.g., [3],[4],[6],[8],[10],[11],[12],[14],[15],[16],[23],[24],[25],[26],[29],[30],[31],[33],[34],[35],[36],[37],[38],[39]). Only about ten entries point to actual publications ([2],[5],[7],[9],[17],[19],[20],[21],[22],[32]). Reference [1] is itself another "3D Gaussian Splatting: A Survey" hosted on a paper-reading site.
- **One reference invoked for many unrelated claims.** [23] (a Zhihu survey post) is used to support the SIGGRAPH 2023 best-paper claim, voxel memory costs, point-cloud convolution limitations, Mip-Splatting's 2D dilation replacement, 4D GS, and the distinct contributions of Lee et al., Girish et al., Katsumata et al., Shao et al., Yang et al., Chung et al., Xiong et al., and Zhu et al. [11] and [4] are similarly load-bearing across a dozen unrelated methods. This matches the rubric's flagged pattern of a single reference repeatedly invoked for substantially different claims without explanation.
- **Ambiguous citation dumps.** §5's opening attributes a single generic sentence to fourteen references: "[5,8,10,16,20,21,22,23,24,29,30,32,34,39]"; the preceding paragraph uses "[3,4,6,11,15,16,25,27,31,33]". It is impossible to tell which source supports which claim.
- **Uncited bibliography entries.** [13] ("3D Gaussian Splatting论文阅读笔记") and [28] ("3D Gaussian Splatting技术复现与代码解读") never appear in the text.
- **Bibliographic form is incomplete and inconsistent.** No entry lists authors, venue, or year; entries are title + URL only, mixing Chinese blog titles with English paper titles. Reference titles are pasted into the prose as method identifiers: "`dn_splatter_enhancing_gaussian_splatting_with_depth_and_normal_priors_for_indoor_scene_reconstruction` introduces an adaptive depth loss" (§4.7) and "`fregs_通过渐进频率正则化实现3d高斯溅射` proposes a progressive frequency regularization technique" (§4.7).
- Credit is given for consistent numbering: every in-text bracket resolves to an existing list entry, and a minority of claims (Grendel [18], K-D tree partitioning [2], SE-GS [20], DN-Splatter [19], 3DLS [22], FreGS [32], VcEdit [35]) are tied to identifiable primary or near-primary sources. This keeps the score at 2 rather than 1, but the systematic substitution of blogs for the primary literature is pervasive.

---

### 7. Writing Quality & Editorial Consistency

**Score: 2**

**Critical observations:**
- The prose itself is fluent and register-appropriate, but the document carries multiple, frequent classes of editorial defects that a competent revision would have removed.
- **Broken mathematics.** §3.2 contains at least four empty equation placeholders ("\"), leaving sentences such as "The world-space covariance $\Sigma$ itself is often defined using a scaling matrix $S$ and a rotation matrix $R$: \ [12]." This directly impairs interpretation of the survey's core technical contribution.
- **Generation artifacts left in the text.** §4.6: "the specific mechanisms ... are not detailed in the provided digest for FDGaussian"; §5.7 ends with "All expressions in this content have been checked for syntax correctness and parenthesis integrity to ensure compatibility with KaTeX. Any expressions involving macros not supported by KaTeX (for example, the $SE(3)$ fields) have been appropriately converted." The SLAM table contains "(Implicit in text, focus on LiDAR initialization)" and "(Implicit in text, focus on semantic information)" as affiliation cells. These give a strongly mechanically assembled appearance.
- **Inconsistent naming.** The same method appears as "FreGS" (§4.3, §5.1), "FRegS" (§4 preamble, §4.8), and a Chinese-file-slug (§4.7); "FDGaussian" vs. "`fdgaussian`"; "FD-Gaussian" (§4.8); "Gaussian Splatting SLAM" vs. "GaussianSplattingSLAM and GaussianSLAM" (§5.2); "Tiled-based Rasterizer" vs. "tile-based rasterizer". Raw repository flags (`--antialiasing`, `diff-gaussian-rasterization`) are used as if they were method names.
- **Figures are unnumbered, uncaptioned, and never referenced.** Three images ("Key Advancements for NeRF Acceleration", "Diverse Applications of 3D Gaussian Splatting", "Key Future Research Directions for 3DGS") are dropped into §2, §5, and §6 with no figure number, no caption, and no in-text discussion. Tables likewise carry bold pseudo-titles rather than numbered captions and are never cited by number.
- **Redundancy at scale.** The §2 preamble duplicates §2.1–2.4 (including identical equations); §4, §5, and §6 preambles duplicate their subsections; the FreGS formulation is printed twice. The document also opens with two consecutive H1 headings ("# A Survey on 3D Gaussian Splatting" followed by "# 0. A Survey on 3D Gaussian Splatting").
- Terminology (mean/covariance/opacity/SH, ADC, densification/pruning) is otherwise used consistently, which prevents a score of 1; but the frequency and interpretive impact of the defects above exceed "isolated lapses."