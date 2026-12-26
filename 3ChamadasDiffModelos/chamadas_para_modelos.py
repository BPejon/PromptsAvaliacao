import ast
import json
import os
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_ROOT = Path(__file__).resolve().parent

SYSTEM_PROMPT = """
You are an expert academic reviewer. For the given technical survey, assign integer scores (1–5) for the following seven dimensions. Your evaluation must be rigorous, evidence-driven, domain-aware, and consistent with the rubric below.
Evaluate the survey based on its stated scope, objectives, and framing.
Before the Results, print the model that you are using to evaluate.
"""
EVALUATION_PROMPT = """

# Evaluation Score Prompt

## 1. Coverage

**Question:** Does the survey appropriately cover the major concepts, approaches, subfields, and representative developments relevant to its stated scope?

5: Covers the major foundational and emerging areas required by the scope, with appropriate selectivity and balance. Important areas are represented through meaningful discussion rather than simple enumeration.
4: Covers most major areas and several relevant recent developments. Minor omissions or imbalances exist but do not substantially affect the survey.
3: Covers many relevant areas but is noticeably uneven, shallow, or incomplete. Some important areas are missing or insufficiently developed.
2: Covers only a limited subset of the relevant landscape, or gives disproportionate attention to selected areas while omitting several important ones.
1: Major areas are substantially omitted, misrepresented, or outdated relative to the stated scope.

**Penalty:** Penalize the score if the survey is dominated by long enumerations of topics or papers without meaningful prioritization, depth, or conceptual organization.

**Important:** Do not require a survey to cover every possible topic. Reward appropriate selection and completeness relative to the declared scope, not maximum breadth.

Examples of problems to consider:
• Important concepts, approaches, or subfields within the stated scope are omitted.
• Major or representative developments are insufficiently represented.
• Coverage is substantially unbalanced without justification.
• A relevant area is mentioned but not developed enough to support the survey's objective. 

## 2. Relevance

**Question:** Does the content consistently support the stated scope, objective, research question, and framing of the survey?

5: Virtually all substantive content directly advances the survey's purpose. Background material is concise and clearly motivated; topics that might initially appear peripheral are explicitly connected to the central scope.
4: Content is strongly aligned with the stated purpose, with only occasional unnecessary material or minor digressions.
3: The survey is generally relevant, but some sections are weakly connected to its purpose or contain excessive background or generic discussion.
2: Several sections are only loosely related to the stated objective, and generic or peripheral material substantially reduces focus.
1: Large portions of the survey diverge from its intended scope or purpose.

**Penalty:** Penalize the score if significant portions of the paper provide generic background that substitutes for domain-specific review, analysis, or synthesis.

**Important:** Do not penalize background information when it is necessary to establish concepts required to understand the survey.

Examples of problems to consider:
• Substantial discussion falls outside the stated scope or research question.
• Sections or paragraphs do not clearly contribute to the survey's objective.
• Background material is disproportionately extensive relative to its relevance.
• The survey introduces topics that are not connected back to its central framing. 

## 3. Structure

**Question:** Is the survey logically organized, well-sectioned, and progressively developed?

5: The organization reflects meaningful conceptual, methodological, historical, or thematic relationships. Ideas build progressively, dependencies are clear, and transitions support the overall argument.
4: The survey has a clear and readable structure, with logical sequencing and generally effective transitions.
3: The overall outline is reasonable, but some sections lack conceptual layering, contain abrupt transitions, or feel weakly connected.
2: Topics are frequently presented as a list rather than as a coherent structure; transitions and progression are weak or unclear.
1: The organization is substantially disorganized or incoherent, making the survey difficult to follow.

**Penalty:** Penalize the score if the organization is dominated by rigid, repetitive section templates or paper-by-paper descriptions without meaningful conceptual grouping or progression.

**Important:** A chronological, methodological, thematic, or other organizational strategy is acceptable when it is appropriate to the survey's purpose. Do not reward or penalize a particular organizational scheme merely for its form.
Visual and tabular elements should be appropriately positioned and integrated into the narrative. Flag atypical placement when figures or tables introduce detailed analysis before the relevant concepts have been developed, or introduce substantive new material in the Conclusions. Do not penalize atypical placement when the element serves a clear introductory or summarizing function and is appropriately discussed.

Examples of problems to consider:
• Sections or subsections appear in an illogical order.
• Important ideas are introduced without sufficient context or later than expected.
• The organization is primarily a sequence of paper-by-paper summaries rather than a coherent progression.
• Conclusions or transitions do not follow naturally from the preceding discussion. 

## 4. Synthesis

**Question:** Does the survey analyze and integrate prior work into meaningful categories, comparisons, relationships, trends, trade-offs, gaps, or conceptual frameworks?

5: Provides strong analytical synthesis of the literature. Identifies meaningful relationships, differences, trends, trade-offs, research gaps, or conceptual patterns and uses them to develop useful taxonomies, frameworks, comparisons, or design spaces.
4: Provides substantial synthesis and comparison. Related works are meaningfully grouped or contrasted, although some opportunities for deeper analysis remain.
3: Goes beyond simple description in places, but synthesis is uneven or relatively shallow. Some categories or comparisons are provided without fully developing their implications.
2: Provides little synthesis; most works or methods are described independently with limited discussion of relationships, differences, trade-offs, or trends.
1: Essentially an enumeration of papers, methods, or topics with no meaningful analytical integration.

**Reward:** Meaningful taxonomies, comparative tables, conceptual diagrams, design spaces, or analytical frameworks that improve understanding of relationships within the literature.

**Penalty:** Penalize the score if the survey predominantly describes works independently without meaningful connections, comparisons, grouping, or interpretation.

**Important:** Do not reward the mere presence of tables, figures, taxonomies, or frameworks. They count as evidence of synthesis only when they expose meaningful relationships, differences, trends, trade-offs, or gaps. A taxonomy should reflect meaningful distinctions in the literature rather than categories imposed arbitrarily by the survey.

Examples of problems to consider:
• The survey mainly summarizes individual studies without integrating them.
• Related approaches are not grouped into meaningful categories.
• Important similarities, differences, trade-offs, or relationships are not discussed.
• Trends, research gaps, or emerging directions are asserted without being derived from the reviewed literature.

## 5. Accuracy & Evidence

**Question:** Are the survey's substantive claims, descriptions, comparisons, and conclusions internally consistent, appropriately qualified, and adequately supported by the evidence presented in the survey?

5: Claims are consistently precise, internally consistent, appropriately qualified, and supported by citations or other evidence presented in the survey. Results, methods, contributions, limitations, and conclusions are described without apparent contradictions or unjustified extrapolation.
4: Claims are generally precise, consistent, and appropriately supported, with only minor overstatements, ambiguities, or insufficiently qualified claims.
3: The survey is broadly coherent and plausible, but contains noticeable overgeneralizations, ambiguities, unsupported assertions, or conclusions that extend beyond the evidence presented.
2: Multiple substantive claims are weakly supported, internally inconsistent, substantially overgeneralized, or presented with more certainty than the evidence in the survey warrants.
1: The survey contains pervasive contradictions, unsupported assertions, implausible claims, or conclusions that substantially exceed or conflict with the evidence presented.

**Important:** Evaluate accuracy and evidential support based only on the content and evidence available in the survey. Do not assume that a claim is factually correct merely because it is stated confidently or accompanied by a plausible citation. Do not attempt to verify claims against external literature that is not provided.

Examples of problems to consider:
A study's method, findings, or contribution are described inconsistently within the survey.
A conclusion is substantially stronger than the evidence or discussion presented.
Quantitative results are reported inconsistently in different sections.
The survey makes broad claims about trends, superiority, or state of the art without sufficient support in the presented evidence.
Limitations or contradictory evidence discussed elsewhere in the survey are ignored when drawing conclusions.
Interpretations or hypotheses are presented as established findings without appropriate qualification.

## 6. Citation Integrity

**Question:** Are citations used consistently, appropriately, and sufficiently throughout the survey, based on the information available in the review itself?

5: Citations are consistently present where substantive claims require support, are clearly associated with the claims they are intended to support, and are used consistently throughout the survey. References and in-text citations appear internally consistent, with no apparent internal inconsistencies, duplication, or other systematic citation problems suggestive of fabricated references.
4: Citation practice is generally strong, with only minor omissions, ambiguities, bibliographic inconsistencies, or uneven citation density.
3: Citation practice is mixed. Some important claims are adequately cited, but others lack citations, use ambiguous citation placement, or show noticeable bibliographic inconsistencies.
2: Important claims frequently lack citations, citation placement is often unclear, or the bibliography and in-text citations contain multiple inconsistencies or irregularities.
1: Citation practice is seriously compromised, with pervasive missing citations, substantial inconsistencies between in-text citations and the reference list, apparent fabricated references, or widespread citation-related problems.

**Important:** Evaluate citation integrity only from information available in the survey. Do not assume that a cited source supports a claim unless this can be established from the survey itself. Do not penalize a citation simply because the cited source cannot be externally verified.

Examples of problems to consider:
Important substantive claims have no citation where one would reasonably be expected.
Citations are placed so ambiguously that it is unclear which claim they support.
In-text citations do not correspond consistently to entries in the reference list.
Author names, publication years, titles, or citation identifiers are inconsistent within the survey.
A reference is repeatedly invoked for claims that are substantially different, without sufficient explanation in the review.

## 7. Writing Quality & Editorial Consistency

**Question:** Is the survey professionally written, clear, coherent, and consistent in terminology, tone, and presentation?

5: Writing is polished, clear, coherent, and consistently professional. Terminology is well defined and used consistently; prose is appropriately academic; formatting and citation presentation are stable; stylistic variation is purposeful rather than mechanical.
4: Writing is generally clear and professional, with only isolated inconsistencies in terminology, phrasing, formatting, or tone.
3: Writing is understandable but contains noticeable inconsistencies in terminology, phrasing, formality, paragraph structure, or presentation.
2: Frequent stylistic or terminological inconsistencies reduce readability or give the survey an uneven or mechanically assembled appearance.
1: Writing is substantially unclear, poorly edited, unprofessional, or inconsistent, seriously impairing readability.

**Penalty:** Penalize the score only when inconsistencies are frequent and substantial enough to impair readability or interpretation, not for isolated lapses.

**Important:** Do not penalize minor stylistic variation when it improves clarity or appropriately reflects differences between sections.

Examples of problems to consider:
• Ambiguous, repetitive, fragmented, or difficult-to-follow prose.
• Inconsistent terminology, abbreviations, capitalization, notation, or naming conventions.
•  Duplicated references, inconsistent bibliographic entries for the same work, or references listed in the bibliography but never cited in the text.
• Figures, tables, or other numbered elements that are not referred to or discussed in the text.
• Figures or tables with inadequate captions or inconsistent numeration.

## Review Policy

Penalize listing without depth, unsupported claims, citation misuse, generic background inflation, mechanical template repetition, and lack of conceptual integration.
Reward appropriate selectivity, meaningful coverage, conceptual synthesis, structured comparisons, analytical insight, accurate representation of prior work, and strong citation support.
Do not reward the mere presence of tables, figures, taxonomies, references, or formal language. Evaluate the quality and function of these elements.
Do not penalize a survey simply because it does not cover every possible topic. Judge coverage relative to the declared scope and purpose.
Do not assume that confident or fluent writing indicates factual accuracy.
Evaluate each criterion independently. Avoid allowing strengths or weaknesses in one dimension to automatically determine scores in another. When the same issue affects multiple dimensions, assess its distinct consequences for each dimension rather than automatically penalizing the survey multiple times. 
Use the full 1–5 scale when warranted. Do not assign extreme scores merely to create score variation.
Scores should reflect the quality of the survey, not the perceived quality of the language model that generated it.
Score calibration: Do not apply automatic score caps based on isolated weaknesses. A penalty should affect the score in proportion to the severity, frequency, and impact of the problem. A score of 3 should represent genuinely moderate or mixed quality, not serve as a default ceiling whenever a weakness is detected.
Do not let a single local problem determine the score for an entire criterion unless the problem is pervasive or materially affects the overall quality of that dimension.

## Evaluation Procedure

Your evaluation should follow two steps.

### Step 1: JSON Scores

Return a valid JSON dictionary with integer values from 1 to 5 for each criterion.
Example:

```json
{
  "coverage": 5,
  "relevance": 4,
  "structure": 4,
  "synthesis": 3,
  "accuracy_evidence": 4,
  "citation_integrity": 3,
  "writing_quality_consistency": 4,
}
```

### Step 2: Evaluation Notes

First, provide a concise overall assessment of 2–5 sentences, identifying the most important strengths and weaknesses of the survey.
Then, for each of the seven criteria, provide:
Score: the assigned integer score;
Critical observations: the specific strengths and/or weaknesses that justify the score;
Evidence: concrete examples from the survey whenever possible.
Do not merely restate the rubric or the score. Explain why the survey received that score.
For Accuracy & Evidence and Citation Integrity, explicitly identify any claims, descriptions, or citations that appear unsupported, internally inconsistent, ambiguous, or potentially problematic based on the information available in the survey itself. Do not claim that a citation is mismatched or fabricated unless this can be established from the survey. 
The output must be in markdown format.

## Survey to Evaluate

Report Content:

"""

# Prompt and article evaluated by all configured providers.

ARTIGO = r"""

# Langmuir and Langmuir-Blodgett Films: Foundations, Frontiers, and Future Directions in Interfacial Molecular Engineering

## Contents

1. Introduction 2
2. Fundamentals of Langmuir Monolayers 8
    2.1 Formation and Molecular Requirements 8
    2.2 Surface Pressure-Area Isotherms 9
    2.3 Phases and Phase Transitions 11
    2.4 Factors Affecting Monolayer Stability and Organization 13
    2.5 Characterization Techniques for Langmuir Monolayers 15
3. Langmuir-Blodgett Film Deposition Techniques 16
    3.1 Vertical Dipping Method (Langmuir-Blodgett) 16
    3.2 Horizontal Lifting Method (Langmuir-Schaefer) 19
    3.3 Factors Influencing LB Film Transfer 19
    3.4 Transfer Ratio and its Significance 21
    3.5 Techniques for Controlling Film Thickness and Uniformity 22
4. Characterization of Langmuir-Blodgett Films 23
    4.1 Spectroscopic Techniques 23
    4.2 X-ray Scattering and Diffraction Techniques 26
    4.3 Microscopic Techniques 28
    4.4 Ellipsometry 30
    4.5 Other Characterization Methods 30
5. Applications of Langmuir-Blodgett Films 31
    5.1 Molecular Electronics 33
    5.2 Sensors 35
    5.3 Optics 38
    5.4 Biomaterials and Biomimicry 40
6. Advanced Topics and Emerging Trends 41
    6.1 Novel Materials for Langmuir-Blodgett Films 43
    6.2 Advanced Control over Film Architecture 45
    6.3 Innovations in Langmuir-Blodgett Deposition Methods 46
    6.4 Emerging Technological Frontiers 48
    6.5 Synergistic Integration with Other Nanofabrication Techniques 50
7. Challenges and Future Directions 52
8. Conclusion 57

## Abstract

This review provides a comprehensive survey of Langmuir (L) and Langmuir-Blodgett (LB) film technology, a cornerstone technique for fabricating highly ordered, ultrathin molecular assemblies with nanoscale precision. Beginning with the fundamental principles governing the behavior of amphiphilic molecules at fluid interfaces (Langmuir films) and their controlled transfer onto solid supports (Langmuir- Blodgett films), we trace the historical development and highlight the defining characteristics of these systems, including precise thickness control, high molecular order, and defined molecular orientation. The paper discusses essential characterization methodologies crucial for probing the structure and properties of these nanostructured films. We critically examine the diverse applications where L/LB technology has enabled significant advancements, spanning chemical and biological sensors, electrochemical interfaces, biomimetic studies of membrane biophysics and drug interactions, and emerging energy storage solutions. While comparing L/LB with alternative methods like self-assembled monolayers (SAMs) and layer-by-layer (LbL) assembly, the unique strengths of Langmuir techniques for studying interfacial phenomena and LB deposition for constructing complex, predefined molecular architectures are emphasized. Finally, we explore the future trajectory of the field, focusing on the integration of novel functional materials, advancements in instrumentation and characterization, the synergistic potential of computational modeling (MD, DFT) and artificial intelligence (AI/ML) for rational design and optimization, and the enduring role of L/LB films in fundamental nanoscience and specialized, high-value technological applications within the nanoarchitectonics framework.

## 1 Introduction

Langmuir-Blodgett (LB) film technology represents a sophisticated and historically significant method for fabricating highly ordered molecular assemblies at interfaces and transferring them onto solid supports [1, 2]. The process begins with the formation of a Langmuir film, which is essentially a monomolecular layer of amphiphilic molecules organized at the air-water interface [3, 4]. These molecules, typically possessing a hydrophilic head group and a hydrophobic tail, spontaneously arrange themselves when spread from a volatile solvent onto an aqueous subphase, as depicted in Figure 1(a). Subsequent compression using movable barriers reduces the area available to the molecules, forcing them into increasingly ordered two-dimensional phases, monitored by measuring the surface pressure as a function of the area per molecule (Π-A isotherms). When these precisely organized Langmuir films are systematically transferred, layer by layer, onto a solid substrate withdrawn from or dipped into the subphase (Figure 1(b)), the resulting structures are termed Langmuir-Blodgett films [5, 6]. This technique allows for the construction of ultrathin organic films with thicknesses controlled at the nanometer level, often down to a single molecular layer, exhibiting a high degree of structural order and defined molecular orientation, as shown schematically for multilayer deposition in Figure 1(c) and (d) [7]. The origins of this field can be traced back over a century, building upon initial observations of oil spreading on water, famously documented by Benjamin Franklin. Agnes Pockels, working in her home laboratory in the late 19th century, developed early versions of the trough apparatus and made fundamental observations on the behavior of surface films. Irving Langmuir significantly advanced the field in the early 20th century through systematic studies of monolayer properties, developing the Langmuir trough and providing a theoretical framework for understanding interfacial phenomena, work for which he received the Nobel Prize in Chemistry, as documented in the historical accounts of the field (e.g., Vu et al.) [6]. His collaborator, Katharine Blodgett, subsequently pioneered the technique for transferring these monolayers onto solid substrates in the 1930s, demonstrating the possibility of building multilayer structures with controlled thickness. Later, researchers like Hans Kuhn expanded the conceptual framework, envisioning the construction of complex supramolecular systems or ”organizates” by assembling molecules with specific functions in a predetermined architecture within LB films, paving the way for investigations into energy and electron transfer processes at the molecular level. Despite periods of varying research intensity, interest in LB films has persisted, fueled by their unique capabilities for molecular engineering [1, 8]. The defining characteristics of LB films stem directly from their fabrication method. They are inherently ultrathin, with individual layer thicknesses determined by the length of the constituent molecules, typically ranging from one to several nanometers [9, 10]. The layer-by-layer deposition process allows for precise control over the total film thickness [11, 12] and enables the creation of complex multilayer structures with alternating compositions (heterostructures). Perhaps most importantly, under optimal conditions, LB films exhibit a high degree of molecular order, both within each layer (intralayer order) and in the stacking arrangement between layers (interlayer order) [13, 14]. This results in highly anisotropic films with distinct properties parallel and perpendicular to the substrate surface. The ability to control molecular orientation relative to the substrate is another key feature, often involving amphiphilic molecules with distinct head groups interacting with the substrate or subphase, hydrophobic tails providing cohesive interactions, and potentially a terminal functional group (X) interacting with the ambient phase, as schematically illustrated in Figure 2. These properties collectively make LB films ideal model systems for studying phenomena in confined dimensions and for designing materials with tailored functionalities based on molecular architecture. The unique structural control offered by the LB technique has established its importance across a wide spectrum of scientific and technological domains [5, 17, 1]. In molecular and organic electronics, LB films have been explored as ultra-thin gate dielectrics, active layers in field-effect transistors (FETs) [18, 19], components in rectifying diodes, and templates for nanolithography [20]. The precise thickness control and potential for ordered semiconducting or insulating layers were particularly attractive, although practical device integration remains challenging, a point discussed in several reviews assessing the applied potential of these films (e.g., Oliveira et al., Schwartz, Vincett). Sensor technology represents another major application area [21, 22]. The high surface-area-to-volume ratio, ordered structure, and ability to incorporate specific receptor molecules (e.g., polymers, nanoparticles, biomolecules like enzymes or antibodies) make LB films highly suitable for detecting gases, chemicals in solution, and biological analytes with high sensitivity and selectivity [23, 22]. In biophysics and biomaterials science, LB films serve as valuable models for biological membranes [24, 25]. Lipid monolayers and multilayers mimic the structure of cell membranes, allowing researchers to study membrane fluidity, phase behavior, protein-lipid interactions, and the effects of drugs or toxins under controlled conditions. Furthermore, the technique can be used to immobilize proteins and other biomolecules with controlled orientation for applications in biosensors and biocompatible coatings [26, 27]. In optics and photonics, the precise control over thickness and refractive index enables the fabrication of optical waveguides, anti-reflection coatings, and structures for studying surface plasmon resonance or non-linear optical effects. The ability to incorporate dyes and other optically active molecules allows for investigations into energy transfer and the creation of specialized optical components. More broadly, in materials science and nanotechnology, the LB technique is a fundamental tool for creating well-defined nanostructures, studying self-assembly processes at interfaces, and exploring the properties of materials in two dimensions, contributing significantly to the concept of ”nanoarchitectonics” [28, 29, 30]. The method is versatile, applicable not only to classical amphiphiles like fatty acids but also to polymers [7], nanoparticles, proteins, DNA [31], and even 2D materials like graphene or transition metal dichalcogenides, often requiring modifications to the standard procedures.

Figure 1: Conventional schematic of the LB technique using a hydrophilic substrate. In the first step (a), a suitable amphiphilic molecule is dissolved in a volatile solvent that is then spread at the air—water interface to form a Langmuir monolayer. With a barrier, the area of the trough can be altered to change the local density of the molecules, and usually the local organization and order as well. To form the LB film (b), a substrate is passed through the interface a given number of times, with each pass adding another monolayer to the LB film with alternating molecular orientations (c) and (d). Adapted from Schwartz, D., 1997 [15].

Figure 2: Molecules attached to a surface shown schematically. They consist of a head group attached to a substrate, some interior group (most often an alkyl chain) which provides cohesive in- teractions, and a terminal functional group (X) which interacts with the ambient phase. Adapted from Swalen, J., et al., 1987 [16].

Figure 3: Effects of aging on thin films of surfactants and polymers shown schematically. Adapted from Swalen, J., et al., 1987 [16].

Despite their remarkable capabilities, LB films face several challenges and limitations that have hindered their widespread commercial application. One major issue is the mechanical stability and robustness of the films, particularly those made from simple, small amphiphilic molecules, which can be prone to defects like pinholes and may degrade over time or under harsh conditions. Film properties can change over time due to aging effects, involving molecular rearrangement, desorption, or chemical degradation, as schematically shown in Figure 3. While using polymers or cross-linkable molecules can improve stability, it may compromise the degree of order. The deposition process itself can be slow and requires careful control of experimental parameters (subphase purity, temperature, vibration isolation, deposition speed, surface pressure), making large-scale, high-throughput fabrication difficult and potentially costly. Reproducibility can also be a concern. Furthermore, alternative thin-film fabrication techniques have emerged, such as self-assembled monolayers (SAMs) and layer-by-layer (LbL) assembly. SAMs offer robust, chemisorbed monolayers on specific substrates, while LbL assembly provides a simpler, more versatile method for building robust multilayer films from a wider range of (often water-soluble) materials, albeit typically with less molecular-level order than ideal LB films; these comparisons regarding robustness and manufacturing ease are frequently highlighted in the literature (e.g., Oliveira et al., Fang et al.). Consequently, while LB technology remains unparalleled for achieving exquisite control over molecular architecture in ultrathin films for research and specialized applications, these competing techniques are often preferred for applications demanding greater robustness or ease of manufacturing. This survey aims to provide a comprehensive overview of the field of Langmuir and Langmuir-Blodgett films [32, 1, 5]. It will delve into the fundamental principles governing the behavior of molecules at the air-water interface [33], describe the various techniques used for film deposition [2], and discuss the array of methods employed for characterizing the structure and properties of these unique molecular assemblies [34, 35]. Emphasis will be placed on highlighting the diverse applications where LB films have made significant contributions or hold considerable potential, ranging from electronics [36, 37] and sensors [38, 39, 40] to biomimetic systems [5] and advanced materials [41]. The review will also touch upon recent advancements, emerging trends, inherent challenges, and future directions in this enduring area of surface and materials science.

The structure of this survey is organized as follows: Section 2 will cover the fundamental principles of Langmuir monolayers, including molecular interactions at the air-water interface, phase behavior, and thermodynamics. Section 3 will detail the Langmuir-Blodgett and related deposition techniques used to transfer monolayers onto solid substrates [5, 1]. Section 4 will discuss the various experimental techniques employed to characterize the structure, morphology, and properties of LB films [35, 42]. Section 5 will provide an overview of the key application areas of LB films [43, 44]. Section 6 will explore advanced topics and emerging trends, including the use of nontraditional materials and novel fabrication approaches [4, 45]. Section 7 will address the current challenges and outline future prospects for the field. Finally, Section 8 will summarize the key aspects discussed throughout the survey.

## 2 Fundamentals of Langmuir Monolayers

The study of Langmuir monolayers represents a cornerstone in surface science, providing a controllable system for investigating the behavior of molecules confined to a two-dimensional interface, typically the air-water interface [33]. These monolayers serve as precursors for Langmuir-Blodgett (LB) films [46, 1] and offer valuable insights into interfacial phenomena relevant to fields ranging from materials science to biophysics [47, 48, 49]. A Langmuir monolayer is fundamentally a single layer of molecules formed spontaneously or by controlled spreading at the boundary between two immiscible phases, most commonly air and water. The formation and stability of such monolayers depend critically on the molecular nature of the constituent species.

### 2.1 Formation and Molecular Requirements

Substances capable of forming stable Langmuir monolayers must generally satisfy two primary criteria: amphiphilicity and insolubility in the subphase (typically water). Amphiphilicity refers to the dual chemical nature of the molecule, possessing distinct hydrophilic (water-loving) and hydrophobic (water-fearing) parts. The classic examples are long-chain fatty acids, alcohols, or phospholipids, where a polar head group (e.g., −COOH, −OH, phosphate group) constitutes the hydrophilic moiety, and a long alkyl chain (−CnH2n+1) forms the hydrophobic tail. The hydrophobic part ensures the molecule’s insolubility or extremely low solubility in the aqueous subphase, preventing it from dissolving into the bulk. Simultaneously, the hydrophilic head group must exhibit sufficient affinity for the water surface to anchor the molecule effectively at the interface. The preparation of a Langmuir monolayer typically involves dissolving the amphiphilic compound in a volatile organic solvent, such as chloroform, hexane, or a mixture thereof. This solution is then carefully deposited, often dropwise, onto the clean surface of the aqueous subphase contained within a specialized apparatus known as a Langmuir trough [50]. The trough is usually constructed from an inert material like polytetrafluoroethylene (PTFE, Teflon) to prevent contamination and ensure chemical inertness. For spreading to occur spontaneously and effectively, the chosen solvent must possess a positive spreading coefficient, S, defined in terms of interfacial tensions (γ) as

$$
S = \gamma_{w/a} - \gamma_{o/a} - \gamma_{w/o} > 0
$$

where w, a, and o denote water, air, and the organic solvent, respectively. A positive S indicates that the reduction in surface free energy upon spreading the solvent over the water surface is favorable [51]. As the volatile solvent evaporates (usually within minutes), the amphiphilic molecules remain, organizing themselves at the air-water interface [33]. The hydrophilic head groups immerse themselves in or interact strongly with the water surface via electrostatic forces (ion-dipole, dipole-dipole interactions, including hydrogen bonding), while the hydrophobic tails orient themselves away from the water, typically extending into the air phase [52]. The balance of forces dictates the initial state of the monolayer; if the adhesion forces (head group-water) dominate over lateral cohesion forces (tail-tail interactions), the molecules tend to spread out, potentially forming a dilute, gas-like phase across the available surface area. Van der Waals interactions between the hydrophobic tails become increasingly significant as the molecules are brought closer together, favoring molecular ordering and condensation [53, 54].

### 2.2 Surface Pressure-Area Isotherms

The thermodynamic state of a Langmuir monolayer is most commonly investigated by measuring its surface pressure-area (π −A) isotherm. This involves systematically varying the surface area available to a fixed number of molecules while monitoring the resulting change in surface pressure at a constant temperature. The Langmuir trough is equipped with one or more movable barriers, typically made of Teflon, which slide across the water surface to compress or expand the monolayer. The total surface area (Atotal) is controlled, and knowing the number of molecules (N) deposited allows calculation of the area per molecule (A):

$$
A = \frac{A_{total}}{N}
$$

often expressed in units of ˚A2/molecule or nm2/molecule. The surface pressure (π) is defined as the reduction in the surface tension of the pure subphase (γ0) caused by the presence of the monolayer (γ):

$$
\pi = \gamma_0 - \gamma
$$

It represents the two-dimensional analogue of pressure in a three-dimensional system and is typically measured in mN/m. The most common method for measuring surface tension (and thus surface pressure) is the Wilhelmy plate method [55, 56]. A thin plate, usually made of roughened platinum or filter paper to ensure zero contact angle (θ = 0), is suspended from a sensitive electrobalance and partially immersed through the interface. The balance measures the downward force (F) exerted on the plate, which includes contributions from gravity, buoyancy, and surface tension acting along the wetted perimeter (p) of the plate. The surface tension is calculated as

$$
\gamma = \frac{F}{p\cos\theta}
$$

Assuming cos θ = 1 for complete wetting,

$$
\gamma = \frac{F}{p}
$$

By measuring γ0 before spreading the monolayer and γ during the experiment, π can be determined continuously as the area per molecule A is varied. A π −A isotherm, obtained by plotting π versus A at constant temperature, provides fundamental thermodynamic information about the monolayer, analogous to a P −V isotherm for a bulk substance [57]. The shape of the isotherm, including slopes, kinks, and plateaus, reveals the different two-dimensional phases the monolayer adopts upon compression and the transitions between these phases [58, 59, 60]. Figure 4 shows a typical experimental π −A isotherm for pentadecanoic acid, illustrating features such as the initial low-pressure region (gaseous phase), the rise in pressure corresponding to the liquid-expanded phase, a plateau or region of changing slope indicating a phase transition (e.g., LE-LC) [61, 62], and a steep increase in the condensed phase region (LC or S) before potential collapse at very small areas [63, 64].

### 2.3 Phases and Phase Transitions

As a Langmuir monolayer is compressed from a large area per molecule, it typically passes through a sequence of phases analogous to the gas, liquid, and solid states of bulk matter, although the two-dimensional nature introduces unique characteristics and additional phases. An example of the features corresponding to these phases in an experimental isotherm is shown in Figure 4. At very large areas per molecule (low surface pressure), the monolayer exists in a Gaseous (G) phase. Here, molecules are far apart, interact weakly, and behave like a 2D gas, exerting minimal surface pressure. Upon compression, the surface pressure begins to rise more steeply, indicating entry into a Liquid-Expanded (LE) phase. In this phase, molecules are closer together and interact more significantly, but the chains retain considerable conformational disorder and lateral mobility, behaving like a 2D liquid. Further compression often leads to a first-order phase transition to a more ordered Liquid-Condensed (LC) phase. This transition is frequently marked by a plateau or a region of significantly reduced slope in the π −A isotherm (visible as a change in slope around 25 ˚A2/molecule in Figure 4), indicating coexistence of the LE and LC phases. In the LC phase, molecules are packed more densely, often with alkyl tails exhibiting higher orientational order (less tilting or more uniform tilting) but still possessing some fluidity. Continued compression leads to a Solid (S) phase, characterized by a very steep slope in the isotherm, indicating low compressibility (seen at areas below approx. 21 ˚A2/molecule in Figure 4). In this phase, molecules are closely packed in a 2D crystalline or quasi-crystalline lattice, with alkyl chains typically adopting an all-trans conformation and oriented nearly perpendicular or at a specific tilt angle to the interface. Positional and orientational correlations are long-ranged, although true long-range positional order may be limited in 2D systems, leading to hexatic phases. Finally, if compression continues beyond the stability limit of the solid monolayer, the surface pressure may level off or decrease abruptly. This signifies Collapse, where the 2D structure breaks down, and the monolayer buckles, folds, or transforms into multilayer structures or 3D aggregates to relieve the excess stress. The compressibility of the monolayer in different phases can be quantified by the surface compressional modulus, C−1 s , defined as

$$
C_s^{-1} = -A\left(\frac{\partial \pi}{\partial A}\right)_T.
$$

It is the 2D analogue of the bulk modulus and reflects the resistance of the monolayer to compression [65, 60]. Different phases exhibit characteristic ranges of C−1 s values, as summarized in Table 1.

Figure 4: A surface pressure (π) vs. molecular area isotherm of a pentadecanoic acid Langmuir monolayer on pure water at about 30°C. Various features of the isotherm can be identified with different structural phases and the transitions between them. Adapted from Schwartz, D., 1997 [15].

Table 1: Typical two-dimensional phases of Langmuir monolayers and their approximate compressional modulus (C−1 s ) ranges.



| Phase | Compressional Modulus C⁻¹ₛ (mN/m) |
|---|---:|
| Gaseous (G) | ∼0 |
| Liquid-Expanded (LE) | 12.5 − 50 |
| Liquid-Condensed (LC) | 100 − 250 |
| Solid (S) | > 250 |

These ranges are approximate and can vary depending on the specific amphiphile, temperature, and subphase conditions. The LE-LC transition region exhibits very low C−1 s values.

Modern characterization techniques, particularly grazing-incidence X-ray diffraction (GIXD) [3] and optical microscopies, have revealed a richer phase behavior than suggested by simple G, LE, LC, S classification, especially for molecules like fatty acids and phospholipids. Several distinct liquid-crystalline or mesophases have been identified [66, 67], often characterized by different degrees of positional order, bond-orientational order, and molecular tilt (magnitude and direction relative to the lattice) [68]. For instance, phases like L2, L′ 2, Ov, LS, S, and CS have been described for fatty acid monolayers [69, 70], exhibiting varying degrees of tilt towards nearest or next-nearest neighbors, or being untilted [71]. Detailed phase diagrams, such as the one presented for n-alkanoic acids in Figure 2 of Schwartz (1997), map the complex interplay of these phases as a function of temperature and surface pressure.

### 2.4 Factors Affecting Monolayer Stability and Organization

The structure, phase behavior, and stability of Langmuir monolayers are sensitive to several experimental parameters. Temperature plays a crucial role, influencing molecular kinetic energy, chain fluidity, and the positions of phase boundaries. Increasing temperature generally shifts phase transitions to higher surface pressures or lower areas per molecule and can induce transitions from more ordered to less ordered phases (e.g., S to LC, LC to LE). The pH of the aqueous subphase is particularly important for amphiphiles with ionizable head groups, such as fatty acids (−COOH) or amines (−NH2). The pH determines the degree of ionization of the head group (e.g.,

$$
\mathrm{-COOH} \rightleftharpoons \mathrm{-COO^-} + \mathrm{H^+}
$$

). Ionization introduces electrostatic repulsion between charged head groups, which tends to expand the monolayer and can significantly alter packing density, phase transitions, and stability. For instance, fatty acid monolayers are generally more expanded and less stable at high pH where the carboxylate form dominates. The ionic strength and specific ion composition of the subphase also exert strong influences. Dissolved ions can screen electrostatic repulsions between charged head groups, promoting condensation. Divalent cations (e.g., Ca2+, Mg2+, Cd2+) can form specific complexes or bridges with anionic head groups (like carboxylates or phosphates), leading to much denser packing, increased stability, altered crystal structures, and potentially inducing ordered phases even at low surface pressures. The type and concentration of ions can thus be used to precisely tune monolayer properties. The interplay between pH and the presence of specific metal cations in forming fatty acid salts at the interface, which is critical for the structure and subsequent transferability in LB deposition, is illustrated by the data compiled in Figure 5, showing the percentage of salt formation as a function of subphase pH for arachidic acid in the presence of various divalent metal ions. Indeed, subphase ions significantly affect film formation, structure, stability, and even electrochemical properties through these interactions with the amphiphilic molecules.

Figure 5: Effect of subphase pH on the percentage of salt formation for arachidic acid films deposited from solutions containing different divalent metal cations, based on various experimental techniques (XPS, FTIR, neutron activation analysis, photometry). Data points are compiled from studies by Kobayashi et al., Petrov et al., and Blodgett, as indicated by symbols. Adapted from Schwartz, D., 1997 [15].

### 2.5 Characterization Techniques for Langmuir Monolayers

While π−A isotherms provide essential thermodynamic information, a deeper understanding of monolayer structure and morphology requires the application of specialized surface-sensitive characterization techniques performed in situ at the air-water interface. Optical Microscopies, such as Brewster Angle Microscopy (BAM) and Epifluorescence Microscopy (EFM), allow direct visualization of the monolayer morphology on mesoscopic length scales (micrometers to millimeters). BAM utilizes the reflection of p-polarized light near the Brewster angle of the pure subphase; the presence of a monolayer alters the reflectivity, providing contrast based on local thickness and refractive index variations. EFM requires doping the monolayer with a small amount of fluorescent probe molecule; variations in probe partitioning or environment between different phases provide contrast, revealing domain shapes, sizes, and phase coexistence. These techniques are invaluable for studying phase transitions, domain growth, and texture. X-ray Scattering Techniques, particularly Grazing Incidence X-ray Diffraction (GIXD) and X-ray Reflectivity (XRR), performed using synchrotron radiation sources, provide detailed structural information at the molecular level. GIXD probes the in-plane molecular packing, yielding information about lattice parameters, symmetry, coherence lengths (domain sizes), and molecular tilt angles and directions. XRR measures the electron density profile perpendicular to the interface, giving precise values for monolayer thickness, roughness, and head group/tail electron densities. Vibrational Spectroscopies, such as Infrared Reflection- Absorption Spectroscopy (IRRAS) and Sum Frequency Generation (SFG) spectroscopy, probe the vibrational modes of the monolayer molecules. IR- RAS, often performed using polarization modulation (PM-IRRAS) for enhanced surface sensitivity, provides information about the chemical composition, conformation (e.g., trans/gauche content of alkyl chains), and average orientation of specific molecular groups relative to the surface normal. SFG, a nonlinear optical technique, is inherently surface-specific and can provide similar information on orientation and conformation. Surface Potential (SP) Measurements determine the change in potential difference across the air-water interface upon formation of the monolayer. This potential arises from the oriented dipoles of the amphiphilic molecules and the reorientation of water molecules at the interface. SP measurements provide insights into the average molecular orientation and the electrical properties of the interface. Collectively, these techniques, often used in conjunction with isotherm measurements, have dramatically advanced our understanding of the complex structures, phases, and interactions within Langmuir monolayers over the past few decades. This detailed understanding of the precursor monolayer is crucial for controlling the structure and properties of the subsequently deposited Langmuir-Blodgett films.

## 3 Langmuir-Blodgett Film Deposition Techniques

Transferring the stable Langmuir monolayer from the air-water interface onto a solid substrate is the defining step in creating Langmuir-Blodgett (LB) films. This transfer process, illustrated schematically in Figure 6, allows the construction of ultrathin films with precisely controlled thickness and molecular architecture. Several methods exist for this transfer, each suited for different monolayer types and applications. The primary methods are vertical dipping (Langmuir-Blodgett) and horizontal lifting (Langmuir-Schaefer), and their success depends critically on understanding and controlling the factors governing the transfer process.

### 3.1 Vertical Dipping Method (Langmuir-Blodgett)

The classical Langmuir-Blodgett (LB) technique uses vertical substrate movement through the compressed Langmuir monolayer at the air-water interface (Figure 7). After spreading an amphiphile solution and evaporating the solvent, movable barriers compress the resulting monolayer to a desired surface pressure (π), typically within a condensed phase identified from the surface pressure-area (π-A) isotherm. The substrate is then immersed (downstroke) and withdrawn (upstroke) at a controlled speed while maintaining constant surface pressure. During these passages, the monolayer transfers onto the substrate. The transfer characteristics depend on monolayer-substrate-subphase interactions. Y-type deposition, the most common mode, involves monolayer transfer during both downstroke and upstroke. For a hydrophilic substrate, the first layer typically adheres during the upstroke (heads to substrate). Subsequent layers add tail-to-tail on the downstroke and head-to-head on the upstroke, forming a centrosymmetric bilayer structure [73]. For a hydrophobic substrate, the first layer usually transfers on the downstroke (tails to substrate), followed by Y-type deposition. Less common are X-type (downstroke only) and Z-type (upstroke only) depositions. While these could theoretically yield non-centrosymmetric films with uniform molecular orientation [74, 75], experimental evidence often shows that films formed by nominal X- or Z-type deposition rearrange into the more stable Y-type bilayer structure. This rearrangement is driven by the system’s tendency to minimize thermodynamically unfavorable hydrophobic/hydrophilic contact mismatches inherent in the idealized X- or Z-type packing, favoring the stable bilayer arrangement found in Y-type films (as discussed by Schwartz, 1997). The stability of true X- or Z-type multilayers remains a significant challenge [13]. The orientation of the outermost layer also depends on the environment: hydrophobic tails typically face air, while polar headgroups face an aqueous phase. Attempts to create air-exposed polar surfaces by halting deposition before the final upstroke often fail due to the removal of the unstable outer layer.

Figure 6: Schematic illustration of basic principles of Langmuir—Blodgett-type methods. (a) Formation of dense monolayer at air—liquid interface (commonly using water as subphase) with amphiphilic molecules (orange, hydrophilic head; gray, hydrophobic tail) upon barrier compression. (b) Transfer of monolayer from liquid surface to substrate through vertical (left) or horizontal deposition (right). (c) Illustration of a typical LB isotherm during compression. Adapted from Fang, C., et al., 2022 [72].

Figure 7: Schematic illustration of the vertical dipping (Langmuir-Blodgett) deposition process. (a) During the downstroke, the substrate moves downwards through the monolayer at the air-water interface. (b) During the upstroke, the substrate moves upwards. In Y-type deposition shown here (assuming initial transfer on downstroke for a hydrophobic substrate), monolayers are transferred during both movements, leading to a bilayer structure.

### 3.2 Horizontal Lifting Method (Langmuir-Schaefer)

The Langmuir-Schaefer (LS) technique offers an alternative horizontal transfer method (Figure 9). Here, the substrate contacts the Langmuir monolayer surface horizontally, adheres to it, and is then lifted away. LS is particularly advantageous for rigid monolayers prone to fracture during vertical dipping or when specific non-centrosymmetric structures are targeted (though stability remains a factor). 

One LS transfer typically deposits a single monolayer. Multilayers can be built by repeating the process, potentially requiring substrate drying between steps. Furthermore, LB and LS methods are versatile tools for assembling nanomaterials, such as aligning nanowires into ordered arrays or crossed structures on a substrate, as depicted in Figure 8 [76, 77]. The LS method generally provides a gentler transfer for delicate assemblies. A combination of LB and LS techniques has also been utilized, for instance, in the assembly of supported lipid bilayers (SLBs) which serve as models for cell membranes [24, 78, 79]; this combination allows for flexibility in creating potentially asymmetric bilayers or incorporating different lipid types that might be difficult to deposit using only one method (as explored by Oliveira Jr et al., 2022). Achieving high-quality LS films requires careful control of contact angle, lifting speed, and monolayer stability [80, 13].

### 3.3 Factors Influencing LB Film Transfer

The success and quality of LB or LS film deposition depend sensitively on various experimental parameters. Precise control is essential for achieving uniform, well-ordered films. Key factors include amphiphile properties, subphase composition, substrate characteristics, and deposition parameters. The amphiphile’s molecular structure (hydrophilic-hydrophobic balance) governs its interfacial behavior and substrate interaction. The Langmuir monolayer’s phase behavior, revealed by the π-A isotherm (illustrated schematically in Figure 6c), dictates the optimal surface pressure for transfer [63]. Deposition typically occurs in a condensed phase (liquid-condensed or solid) ensuring stability and dense packing without collapse [13, 63]. The chosen transfer pressure significantly affects the packing, orientation, and morphology of the transferred molecules [82, 83]. Subphase composition is critical. pH influences headgroup ionization, affecting intermolecular forces and substrate adhesion [84, 85, 86, 87]. Ions (e.g., divalent cations for fatty acids) can stabilize monolayers via complexation [88, 89, 90] and act as ionic bridges, promoting adhesion between the monolayer and charged substrates or between successive layers (a strategy noted by Oliveira Jr et al., 2022). Temperature impacts molecular mobility, viscosity, and phase transitions, influencing transfer quality [91, 92]. High water purity is essential to avoid monolayer disruption. Substrate properties like material, cleanliness, roughness [93], and surface energy (hydrophilicity/hydrophobicity) strongly affect adhesion. Meticulous cleaning [94, 95] and sometimes surface treatments (e.g., silanization) are employed to ensure uniform deposition.

Figure 8: NWs (blue lines) in a monolayer of surfactant at the air—water interface are (a) compressed on a Langmuir—Blodgett trough to a specified pitch. (b) The aligned NWs are transferred to the surface of a substrate to make a uniform parallel array. (c) Crossed NW structures are formed by uniform transfer of a second layer of aligned parallel NWs (red lines) perpendicular to the first layer (blue lines). Adapted from Whang, D., et al., 2003 [81].

Operational parameters require optimization. Dipping/lifting speed must balance smooth transfer against practicality and monolayer stability (typically mm/min to cm/min) [96]. Compression rate during initial monolayer formation affects defect density [97]. Constant surface pressure during transfer is crucial for uniformity [46]. Substrate drainage speed during LB withdrawal correlates with transfer quality [98]. Intermediate drying steps can sometimes improve multilayer formation.

Figure 9: Schematic illustration of the horizontal lifting (Langmuir-Schaefer) deposition process. The substrate makes horizontal contact with the monolayer at the air-water interface, transferring the film upon lifting.

### 3.4 Transfer Ratio and its Significance

The transfer ratio (TR) quantifies deposition efficiency and quality. It is the ratio of the Langmuir monolayer area decrease on the trough (−∆Atrough) to the substrate area coated (Asubstrate) per pass:

$$

TR = \frac{-\Delta A_{trough}}{A_{substrate}}

$$

Instrumentation monitors ∆Atrough needed to maintain constant pressure during transfer. Ideal transfer yields TR = 1, meaning the monolayer area consumed perfectly matches the coated substrate area, indicating complete, conformal transfer without significant area changes due to rearrangement. Deviations signal non-ideal transfer. TR < 1 suggests incomplete adhesion or disruption. TR > 1 might imply multilayer transfer (e.g., collapse) [99] or calibration issues. Negative TR indicates removal of previously deposited material due to poor adhesion. Monitoring TR provides real-time feedback. Consistent TR ≈1 indicates high-quality, uniform growth. Fluctuations or low TR signal problems requiring parameter adjustments. While early researchers used area decrease qualitatively, modern precise TR measurement is indispensable for process optimization [5, 17]. Note that even with TR ≈1, minor molecular packing density changes between the Langmuir monolayer and the LB film can occur, often within measurement uncertainty for well-packed films.

### 3.5 Techniques for Controlling Film Thickness and Uniformity

LB and LS techniques provide exceptional control over film thickness at the molecular scale. Thickness is primarily controlled by the number of deposition cycles. Each successful cycle (e.g., one up-and-down stroke in Y-type LB) adds a defined amount of material, typically a bilayer (2-5 nm). This allows fabrication of films from single monolayers to hundreds of layers with nanometer precision. Achieving uniformity over large areas requires stable, optimized conditions throughout deposition. This includes Langmuir monolayer homogeneity and stability at the target pressure, preventing collapse or dissolution [63]. Precise control of subphase conditions (temperature [92], pH [86, 85, 100], ions [88]) and meticulous substrate preparation are vital. Consistent transfer speeds and accurate pressure maintenance via feedback control are critical. Uniformity correlates with a consistent TR ≈1 for all layers. Inconsistent transfer causes thickness variations and defects. Careful solvent selection for initial spreading [51], sufficient equilibration time after compression, optimized transfer speed and pressure [101], and sometimes intermediate drying steps or surface modifications contribute to uniformity [102]. Subsequent characterization (discussed next) verifies the achieved thickness, uniformity, and structure.

## 4 Characterization of Langmuir-Blodgett Films

The successful fabrication and application of Langmuir-Blodgett (LB) films rely heavily on comprehensive characterization to elucidate their structure, morphology, thickness, molecular arrangement, and potential defects [103, 104, 105]. Given the nanoscale dimensions and often complex hierarchical organization of these films, a diverse suite of analytical techniques is employed, providing complementary information across different length scales

[106]. These methods range from spectroscopic probes sensitive to molecular bonding and orientation [107, 42, 108, 109], to scattering techniques revealing long-range order and layering [110, 111, 112], and microscopic imaging providing real-space visualization of the film’s surface and structure [34, 113, 114, 115]. Understanding the capabilities and limitations of these techniques is crucial for correlating the deposition parameters with the resulting film properties and ultimately, their functional performance. Early studies laid the groundwork, but the advent of modern high-resolution methods, particularly synchrotron X-ray techniques and scanning probe microscopies, has revolutionized our understanding of LB film structure, revealing complexities and inhomogeneities previously inaccessible [116, 117, 118].

### 4.1 Spectroscopic Techniques

Spectroscopic methods are indispensable for probing the chemical composition, molecular conformation, and orientation within LB films. Fourier Transform Infrared (FTIR) spectroscopy is particularly powerful. In its simplest form, transmission FTIR provides information analogous to bulk or solution measurements, identifying characteristic vibrational modes of the constituent molecules and allowing assessment of chemical integrity and composition. Figure 10 displays typical FTIR-ATR spectra for stearic acid LB films [120, 121, 122], showing characteristic peaks such as the carbonyl stretch (C=O) around 1700 cm−1 and methylene/methyl (CH2/CH3) stretching vibrations near 2800-3000 cm−1 [123, 124]. The intensity increase of these peaks with the number of deposited layers typically confirms consistent transfer and film buildup, while peak positions and shapes can offer insights into molecular packing and environment [125, 126, 127]. However, more specialized FTIR configurations yield richer structural information. Grazing Incidence Reflection-Absorption Spectroscopy (GIRAS), also known as Reflection-Absorption Infrared Spectroscopy (RAIRS), performed on reflective substrates (typically metals), exhibits high sensitivity to ultrathin films [128]. Due to the surface selection rule, only vibrational modes with a dipole moment component perpendicular to the reflective surface are strongly detected, making GIRAS exceptionally useful for determining the average orientation of molecular groups relative to the substrate [126, 129, 130]. Figure 11 shows a schematic of a typical experimental setup used for such reflection-absorption measurements. Attenuated Total Reflectance

Figure 10: FTIR-ATR spectra showing the absorbance for Langmuir- Blodgett films of stearic acid deposited on a substrate, with increasing numbers of monolayers (1, 2, 3, 5, and 9 layers). Characteristic vibrational bands, such as C-H stretching modes (around 2800-3000 cm−1) and the C=O stretching mode (around 1700 cm−1), increase in intensity with the number of layers, indicating successful multilayer deposition. Adapted from Kimura, F., et al., 1986 [119].

(ATR) FTIR, where the infrared beam undergoes multiple internal reflections within an IR-transparent substrate coated with the LB film, also enhances surface sensitivity [131, 120]. By using polarized IR light, ATR-FTIR allows for the determination of dichroic ratios for specific absorption bands, which can be quantitatively analyzed to deduce average molecular orientation [132, 133]. Comparing transmission and reflection spectra of the same film can provide quantitative orientation data [109, 108], although careful consideration of optical effects is necessary [134]. FTIR studies have been instrumental in analyzing chain conformation (e.g., quantifying the ratio of trans to gauche conformers in alkyl chains) and verifying the structure of complex or functionalized LB films [135, 136].

Figure 11: Schematic of the IRRAS setup. M1, M2, and M3 are off- axis parabolic mirrors. M1 and M2 each have focal lengths of 120 mm. MCT = mercury cadmium telluride detector. The arrow indicates the shuttling direction. Adapted from Flach, C., et al., 1997 [137].

Raman spectroscopy offers complementary vibrational information to FTIR. While conventional Raman scattering often suffers from low signal intensity for monolayers, Surface-Enhanced Raman Scattering (SERS) can provide enormous signal amplification when the LB film is deposited onto or near plasmonically active nanostructures (e.g., silver or gold nanoparticles or roughened surfaces) [138, 139]. SERS allows for the detection of minute quantities of material [140, 141, 142] and can provide structural information similar to FTIR, sometimes with different selection rules or sensitivities. UV-Visible (UV-Vis) absorption spectroscopy probes electronic transitions within the molecules comprising the LB film [143, 144, 145]. It is particularly useful for films containing chromophores [146, 147], providing information on their concentration, aggregation state (e.g., the formation of J-aggregates or H-aggregates, indicated by characteristic shifts and shape changes in the absorption bands) [148, 149], and interactions [150]. UV- Vis spectroscopy can also be used for monitoring film deposition uniformity across the substrate and, in some cases, estimating film thickness if the molar absorptivity is known.

### 4.2 X-ray Scattering and Diffraction Techniques

X-ray scattering techniques are paramount for determining the long-range order, layer structure, and molecular packing within LB films. X-ray Reflectivity (XRR) (illustrated in Figure 12) is a non-destructive technique that measures the specular reflection of X-rays at grazing incidence angles. The resulting interference pattern (Kiessig fringes) and the decay of reflectivity are highly sensitive to the film’s electron density profile perpendicular to the surface. Analysis of XRR data yields precise measurements of the total film thickness, the thickness of individual layers in a multilayer stack, electron densities of the layers (related to material composition and packing density), and the roughness of the substrate-film and film-air interfaces, as well as internal interfaces. X-ray Diffraction (XRD) probes the periodic arrangements of atoms and molecules [151]. For layered LB films, out-of-plane XRD measurements (often referred to as Small-Angle X-ray Scattering, SAXS, geometry) reveal Bragg peaks corresponding to the lamellar repeat distance (d-spacing) of the multilayer structure [152, 111, 153]. The positions of these (00l) reflections provide a direct measure of the bilayer or monolayer thickness, confirming the quality of the layered assembly [154]. The observation of multiple diffraction orders indicates a high degree of lamellar order [116, 110]. Remarkably, detailed structural information, including Bragg peaks and subsidiary maxima arising from interference effects in films with only a few layers, can be obtained with high-resolution measurements, providing insights into film perfection and substrate quality [155]. To probe the molecular arrangement within the layers (in-plane structure), Grazing Incidence X-ray Diffraction (GIXD) (illustrated in Figure 12) is employed, typically requiring high-intensity synchrotron radiation sources for sufficient signal from monolayers or thin multilayers [3, 156]. In GIXD, the incident X-ray beam impinges on the sample at a very small angle (below the critical angle for total external reflection), generating an evanescent wave that propagates parallel to the surface, thus enhancing surface sensitivity. Diffracted beams exiting the surface provide information about the lateral packing of the molecules [157, 158]. Analysis of GIXD patterns reveals the two-dimensional unit cell parameters of the molecular lattice within the layers, the coherence length (related to the size of ordered domains), and, by analyzing the position and intensity distribution along the Bragg rods (diffraction normal to the surface), the tilt angle and direction of the molecules relative to the surface normal [3, 71]. Techniques like GIXD [159, 160] and orientation-sensitive spectroscopy [130, 161, 126] can yield detailed models of molecular arrangement, as schematically illustrated for cadmium stearate in Figure 13. Other X-ray based techniques also provide valuable information. X-ray Photoelectron Spectroscopy (XPS) identifies the elemental composition and chemical bonding states at the film surface (typically probing the top few nanometers) [162, 163] but requires ultrahigh vacuum conditions. Near-Edge X-ray Absorption Fine Structure (NEXAFS) spectroscopy [164], often performed using synchrotron radiation [165], is sensitive to the orientation of specific chemical bonds relative to the polarization of the incident X-rays, providing complementary orientation information to FTIR [166].

Figure 12: Schematic illustration of X-ray Reflectivity (XRR) and Grazing Incidence X-ray Diffraction (GIXD) geometries for characterizing LB films. In XRR, the specular reflection intensity is measured as a function of the incident angle αi (αf = αi). In GIXD, the incident beam strikes at a fixed grazing angle αi, and diffraction is measured at various in-plane (2θ) and out-of-plane (αf) angles.

### 4.3 Microscopic Techniques

Microscopic techniques provide direct real-space visualization of the LB film’s surface morphology, structure, and defects. Scanning Probe Microscopy (SPM) techniques have become particularly crucial. Atomic Force Microscopy (AFM) is arguably the most widely used technique for LB film characterization. It generates topographical maps of the surface with nanometer or even sub-nanometer vertical resolution and high lateral resolution, capable of resolving molecular lattices under optimal conditions. AFM can be operated in various environments, including ambient air and liquids, making it suitable for studying films under different conditions. It provides quantitative information on surface roughness, domain structures, and the presence and dimensions of defects, revealing surface complexities and inhomogeneities such as domain boundaries, pinholes, cracks, layer stacking faults, variations in molecular packing density across the film, and step heights corresponding to individual molecular layers. Friction Force Microscopy (FFM), often performed concurrently with AFM, measures the lateral forces between the scanning tip and the surface. FFM is sensitive to variations in material properties and surface chemistry, allowing it to differentiate between domains of different composition or molecular orientation that may not be apparent in the topography image. Scanning Tunneling Microscopy (STM) offers the highest lateral resolution, capable of imaging individual atoms and molecules. However, its application is generally restricted to conductive or semiconducting substrates and films, limiting its use for typical insulating LB films, although studies on monolayers or bilayers on suitable substrates have yielded valuable insights into molecular packing. Electron microscopy techniques are also employed, though sometimes limited by sample preparation requirements or potential beam damage. Scanning Electron Microscopy (SEM) provides images of the surface topography, typically with lower resolution than AFM but over larger areas. For insulating LB films, a conductive coating is often required, or low-voltage/lowvacuum modes must be used to prevent charging artifacts. SEM is useful for assessing overall film coverage, large-scale morphology, and macroscopic defects. Transmission Electron Microscopy (TEM) requires electrontransparent samples. LB films can be transferred onto TEM grids or studied in cross-section (requiring complex preparation like ultramicrotomy). TEM offers very high resolution imaging of the film’s internal structure or morphology. The Transmission Electron Diffraction (TED) mode within a TEM provides crystallographic information (lattice parameters, symmetry) from selected small areas of the film [167, 168]. Optical microscopy techniques offer complementary information, often over larger areas and sometimes non-invasively. Polarizing optical microscopy can visualize micrometer-sized domains in thicker LB films that exhibit birefringence due to anisotropic molecular arrangement. Brewster Angle Microscopy (BAM) is a powerful non-invasive technique primarily used to visualize monolayers at the air-water interface during their formation and compression, revealing domain structures, phase transitions, and homogeneity [169, 170, 171, 172]. It relies on the principle that p-polarized light incident at the Brewster angle is not reflected from a pure water surface, but the presence of a monolayer alters the reflectivity, creating contrast. While less common for transferred films, it can still provide information. Fluorescence microscopy requires the incorporation of fluorescent probes or the use of intrinsically fluorescent molecules. It is widely used to visualize domain morphology, phase separation in mixed monolayers [62], and dynamic processes like lateral diffusion (using techniques like Fluorescence Recovery After Photobleaching, FRAP) [173], although the probe itself might perturb the film structure. Differential Interference Contrast (DIC) or Nomarski microscopy enhances contrast based on optical path differences, making it useful for visualizing subtle height variations and surface features in LB films.

### 4.4 Ellipsometry

Optical ellipsometry is a non-destructive technique widely used for accurately determining the thickness and optical constants (refractive index and extinction coefficient) of thin films, including LB films [174, 175]. It measures the change in the polarization state of light upon reflection from the sample surface. By analyzing this change, typically using an optical model that describes the sample structure (substrate, film layers), the thickness and refractive index of the film can be extracted with sub-nanometer precision for thickness. Single-wavelength ellipsometry provides thickness information assuming a known refractive index, while spectroscopic ellipsometry, which measures the polarization change over a range of wavelengths, allows for the simultaneous determination of both thickness and wavelength-dependent optical constants [176, 161]. This provides more detailed information about the material’s electronic structure and can help resolve more complex multilayer structures. Ellipsometry is valuable for routine characterization of film thickness and uniformity after deposition and can also be implemented for in situ monitoring during film growth or modification [177].

### 4.5 Other Characterization Methods

Several other techniques provide specialized information about LB films. Surface potential measurements, often performed using a Kelvin probe, measure the change in work function upon film deposition. This measurement is sensitive to the net dipole moment perpendicular to the surface, arising from the molecules themselves and their arrangement, as well as any surface charges. It provides insights into molecular orientation and interfacial electronic structure. The Quartz Crystal Microbalance (QCM) technique measures changes in the resonant frequency of a quartz crystal oscillator upon deposition of the LB film onto its surface. The frequency change is directly proportional to the added mass, allowing for highly sensitive measurement of the mass deposited per layer (areal density) and monitoring of the deposition process in real-time. QCM with dissipation monitoring (QCM-D) can also provide information about the viscoelastic properties of the film. Neutron Reflectivity (NR) is analogous to XRR but uses neutrons instead of X-rays [178, 179]. Its key advantage lies in the strong difference in scattering length between hydrogen and deuterium [180, 181]. By selectively deuterating components of the LB film or the surrounding medium (e.g., water vapor), NR can provide unique structural information, such as the precise location of specific molecular groups, the extent of interdigitation between layers, or the penetration of solvent molecules into the film structure, which can be difficult to obtain with X-rays [182, 159, 183]. Non-linear optical techniques like Second Harmonic Generation (SHG) [184, 185, 186, 184] and Sum Frequency Generation (SFG) spectroscopy [187, 188] are inherently interface-specific. SHG is sensitive to media lacking inversion symmetry, making it a powerful probe for monitoring molecular orientation and order at surfaces and interfaces [189], particularly for non-centrosymmetric molecular arrangements often targeted in LB films for optical applications [190, 191]. SFG spectroscopy combines an infrared and a visible laser beam to generate light at the sum frequency [192]. It is vibrationally specific, providing information about the orientation and conformation of specific molecular groups directly at the interface [193, 194], similar to IR spectroscopy but with intrinsic surface specificity. These techniques are particularly valuable for probing buried interfaces or for in situ studies. Collectively, this array of characterization tools provides a powerful means to unravel the intricate details of LB film structure and properties, guiding their rational design and application.

Figure 13: Schematic illustration of molecular orientation in 7-monolayer LB film of cadmium stearate. Adapted from Umumera, J., et al., 1990 [108].

## 5 Applications of Langmuir-Blodgett Films

The unique ability of the Langmuir-Blodgett technique to fabricate ultrathin films with precisely controlled thickness, composition, and molecular architecture has opened avenues for a wide array of applications across diverse scientific and technological domains [6, 1, 5]. The capacity to assemble molecules layer-by-layer allows for the creation of highly ordered functional interfaces desirable for electronics, sensing, optics, and biomaterials, although historical challenges related to stability, defects, and scalability have limited widespread commercialization, LB films remain invaluable for research and proof-of-concept demonstrations, inspiring materials science and nanotechnology advancements [32]. The versatility in material choice, ranging from classical amphiphiles like fatty acids to polymers, nanoparticles, and complex biomolecules, further broadens the scope of potential applications [7, 195, 196]. This section explores some of the most significant areas where LB films have made contributions or hold considerable promise, including molecular electronics, sensors, optics, and biomaterials.

### 5.1 Molecular Electronics

The concept of using individual molecules or molecular assemblies as active components in electronic devices, often termed molecular electronics, emerged partly from the need to overcome the perceived miniaturization limits of conventional silicon-based technology. Langmuir-Blodgett films, offering nanometer-scale control over film structure, were identified early on as a promising platform for realizing molecular electronic components. Initial research efforts in the 1970s through the 1990s were significantly motivated by the prospect of creating devices like molecular rectifiers, as theoretically proposed, requiring the precise arrangement of specifically designed molecules, a level of control achievable with the LB technique. Indeed, rectification behaviour was demonstrated in metal/LB film/metal structures incorporating specific molecular designs, such as zwitterionic molecules, fueling expectations for a new paradigm in electronics, as noted in reviews by Oliveira et al. However, translating these concepts into practical devices faced significant hurdles. Fabricating defect-free molecular assemblies over large areas proved challenging, as did establishing reliable electrical contacts between the molecular layer and macroscopic electrodes without damaging the delicate film structure. Addressing the top contact electrode deposition remained a persistent difficulty in fabricating functional molecular junctions based on LB films. Despite these challenges, LB films have found utility in the development of organic electronic devices, particularly organic field-effect transistors (OFETs) [19, 197]. The LB technique allows for the deposition of ultrathin, ordered layers of active semiconductor materials, such as conjugated polymers or functionalized nanomaterials, onto substrate surfaces [1, 20]. For instance, regioregular poly(3-hexylthiophene) (RR-PHT), a well-known conjugated polymer, has been successfully deposited as LB films to fabricate OFETs [197, 198]. The controlled deposition can lead to improved molecular ordering within the film compared to other solution-processing techniques, potentially enhancing charge carrier mobility. Studies have shown that the morphology and molecular arrangement within the RR-PHT LB films, influenced by the deposition method, directly impact the resulting transistor performance, achieving mobilities comparable to or exceeding those of many other polymeric thin-film devices fabricated using LB methods. Similarly, monolayers of molecules like octadecyltrichlorosilane (ODTS), transferred using modified LB techniques, can serve as high-quality gate dielectric layers or surface modification layers in OFETs. The ability to deposit uniform, defect-minimized monolayers over large areas, even on flexible substrates, is advantageous for producing arrays of devices with consistent performance, as demonstrated by uniform mobility maps across wafer-scale OFET arrays based on ODTS monolayers. Figure 14 shows a schematic of a typical OFET structure incorporating an LB film. This bottom-gate, top-contact configuration, as illustrated in the work of Xu et al., typically consists of a substrate (e.g., silicon) acting as the base, upon which a gate electrode is patterned. A dielectric layer (e.g., silicon dioxide or a functional LB layer like ODTS) insulates the gate from the active semiconductor layer, which is deposited as an LB film (e.g., RR-PHT). Finally, source and drain electrodes are deposited on top of the LB semiconductor layer to complete the transistor structure. Beyond transistors, the insulating properties of certain LB films, particularly those made from fatty acids or other long-chain aliphatic molecules, have been explored for applications in thin-film capacitors. The precise control over thickness down to the nanometer scale allows for the fabrication of ultrathin dielectric layers [9]. Early studies investigated the potential of LB films in metal-insulator-semiconductor (MIS) [199] and metal-insulator-metal (MIM) structures. While initial work often suffered from issues related to film defects (pinholes) and electrical stability, the potential for creating highly perfect insulating layers was recognized. Concepts such as ”self-healing” capacitors, where electrical breakdown in one layer might be isolated, were explored, although practical implementation remained limited. Polymerized LB films were proposed to enhance the mechanical and thermal stability of these dielectric layers [200, 201]. While the initial vision of complex molecular circuits built entirely using LB films has not materialized into widespread technology, the technique continues to be a valuable tool for fabricating and studying fundamental aspects of organic and molecular electronic devices [202, 203]. It provides a unique method for controlling molecular organization and film thickness [1, 2], enabling research into structure-property relationships crucial for advancing the field of organic electronics [10].

Figure 14: Schematic diagram illustrating the typical architecture of a bottom-gate, top-contact Organic Field-Effect Transistor (OFET) incorporating an LB film as the active semiconductor layer. Adapted from Xu, G., et al., 2000 [197].

### 5.2 Sensors

The ability to create highly ordered thin films with controlled composition and thickness makes the Langmuir-Blodgett technique particularly well-suited for the fabrication of chemical and biological sensors. Sensing mechanisms often rely on interactions occurring at interfaces, and LB films provide a platform to precisely engineer these interfaces at the molecular level. The technique allows for the incorporation of a wide variety of sensing materials, including conductive polymers, nanoparticles, porphyrins, phthalocyanines, carbon nanomaterials, metal oxides, and biomolecules, often arranging them in structures that optimize their interaction with target analytes. The ultrathin nature of LB films facilitates rapid diffusion of analytes to the active sensing layer, potentially leading to faster response times compared to thicker films. Furthermore, the high degree of molecular order achievable can enhance sensor sensitivity and selectivity. Gas sensing represents a major application area for LB films. Early work, documented in reviews such as those by Oliveira et al. and Vincett, focused on using LB films of conducting polymers or macrocyclic compounds like phthalocyanines [204] and porphyrins [39], where changes in electrical conductivity or optical properties upon exposure to specific gases formed the basis of detection. More recently, research has expanded to include nanomaterials and composite films. For example, LB films incorporating polyanilinefunctionalized multi-walled carbon nanotubes (PANI@MWCNTs) have been developed for ammonia (NH3) detection [205]. The LB technique helps to overcome the aggregation tendency of CNTs and facilitates the formation of ordered films, enhancing sensor performance. Composite LB films containing nanosheets of black phosphorus modified with dyes have demonstrated sensitivity to acidic (HCl) and alkaline (NH3) gases [206], exploiting the different responses of dye aggregates (H-type and J-type) formed within the ordered LB structure. Fatty acid LB films (e.g., arachidic acid, stearic acid) have been employed as sensitive coatings on surface acoustic wave (SAW) devices for the detection of volatile organic compounds like chloroform [207], showing enhanced selectivity compared to other solvents. The number of deposited layers can be precisely controlled to optimize sensitivity. Metal oxide nanowires, such as ZnO, can also be assembled into aligned arrays using LB techniques, creating films suitable for humidity sensing. The alignment achieved via LB deposition can significantly influence the sensing properties compared to randomly oriented nanowire films. Figure 15 illustrates a typical automated experimental setup for testing gas sensors based on SAW devices coated with LB films, as depicted by Gu et al. This setup typically includes a gas source (e.g., an air generator) providing a carrier gas, flow meters (FM) to precisely control the flow rates of the carrier gas and the analyte vapor stream, valves (V1, V2, V3) for switching between pure carrier gas and analyte-containing gas mixtures, a bubbler or similar device to generate a controlled concentration of analyte vapor, and a measurement chamber housing the SAW sensor coated with the LB sensing film. The controlled gas mixture flows through the chamber, allowing interaction with the sensor, and the sensor’s response is monitored. In the realm of biosensing, LB films offer a powerful method for immobilizing biological recognition elements, such as enzymes or antibodies, onto transducer surfaces while maintaining their biological activity [208]. The ordered structure can provide a favorable microenvironment and potentially control the orientation of the biomolecules, enhancing accessibility to target analytes. Enzyme-based biosensors have been developed using LB films containing, for example, glucose oxidase (GOx) for glucose detection [209, 210]. Composite LB films incorporating GOx and gold nanoparticles (AuNPs) have been explored, with different architectures (e.g., mixed layers, alternating layers) influencing the electrochemical response to glucose [211]. Immobilizing GOx within lipid monolayers, such as dipalmitoylphosphatidylethanolamine (DPPE), using the LB technique has also been shown to produce functional glucose sensors where film conductivity changes with glucose concentration [210]. Immunosensors based on LB films have also been demonstrated [212, 213]. Antibodies, such as Immunoglobulin G (IgG), can be transferred as LB films onto electrode surfaces [214, 215]. Studies have shown that LB-immobilized IgG can retain antigen-binding capabilities, potentially offering higher binding efficiency compared to traditional physical adsorption or chemical immobilization methods due to the controlled deposition and layering. Composite LB films of materials like molybdenum disulfide (MoS2) and gold nanoparticles have been used as platforms for immobilizing antibodies specific to dengue non-structural protein 1 (NS1) antigen, creating sensors for dengue fever detection [216]. The combination of nanomaterials and biomolecules within the LB structure allows for sensitive signal transduction. The versatility of the LB technique in incorporating diverse materials and controlling film architecture makes it a valuable platform for developing advanced sensors with improved sensitivity, selectivity, and response times for applications in environmental monitoring [5, 204], medical diagnostics [217, 218], and industrial process control [40, 43].

Figure 15: Schematic diagram of an automated measurement setup for gas sensing using Surface Acoustic Wave (SAW) devices coated with LB films. Controlled gas mixtures are passed through the measurement chamber containing the sensor. Adapted from Gu, W., et al., 2024 [5].

### 5.3 Optics

The precise control over film thickness and refractive index afforded by the Langmuir-Blodgett technique makes it attractive for various optical applications. The ability to construct multilayer structures with alternating materials or specific molecular orientations allows for the engineering of films with tailored optical properties. Historically, one of the earliest proposed applications was the use of fatty acid salt LB films as antireflection coatings, leveraging the ability to create layers with specific thicknesses related to the wavelength of light. Furthermore, the pioneering work by Kuhn and colleagues demonstrated the use of LB films to build complex supramolecular assemblies incorporating dye molecules, enabling fundamental studies of energy transfer processes between molecular layers separated by precisely controlled distances. These studies highlighted the potential of LB films as model systems for understanding and manipulating light-matter interactions at the nanoscale.

Integrated optics, which deals with guiding and manipulating light within thin films, is another area where LB films have been investigated [219, 220]. Fatty acid LB films, as well as films made from polymerizable amphiphiles, have been shown to function as optical waveguides [221]. The thickness of the LB film can be adjusted by the number of deposition cycles to meet the requirements for light confinement, and the refractive index can be tuned to some extent by the choice of molecule or by incorporating metal ions. Early experiments demonstrated waveguiding in fatty acid LB films with relatively low optical losses, particularly when using polymerizable materials to enhance film stability and quality. While achieving the thicknesses required for practical waveguiding (often hundreds of layers) can be challenging due to potential defect accumulation in thicker films, LB films have been proposed as effective post-fabrication cladding layers. Depositing a precisely controlled LB film onto a pre-existing waveguide allows for fine-tuning of its propagation characteristics, which is useful for devices like planar couplers or sensors. The ability to incorporate optically active molecules, such as dyes, into the LB structure also opens possibilities for creating active optical components like planar laser structures or mode filters, although challenges related to photostability and efficiency remain [222]. Nonlinear optics (NLO) is another field where the molecular ordering capabilities of LB films are potentially advantageous. Materials exhibiting second-order NLO effects require a non-centrosymmetric structure. The LB technique allows for the construction of such structures by depositing specific molecules in an oriented fashion or by building alternating layer structures (Y-type vs. Z-type or alternating) [74, 75]. Molecules like certain dyes [190, 185, 186, 223, 224], functionalized polymers [225, 226], or poly(diacetylenes) formed by polymerizing LB films of diacetylene amphiphiles [220, 227] have been investigated for NLO properties such as second harmonic generation (SHG) [228, 185, 186, 223, 224]. While promising results have been obtained in laboratory settings, practical applications have been limited by factors such as achieving sufficient long-range order, phase-matching, and material stability [13]. Functionalized phthalocyanines [229, 230, 231, 232, 233], known for their robustness, have also been incorporated into LB films and studied for their optical and electro-optical properties. Despite the challenges, LB films continue to serve as valuable model systems for studying NLO phenomena in highly organized molecular assemblies.

### 5.4 Biomaterials and Biomimicry

Langmuir-Blodgett films hold significant potential in the field of biomaterials and biomimicry due to their structural similarity to biological membranes and their ability to incorporate and organize biological molecules. Biological membranes, composed primarily of lipid bilayers with embedded proteins, are inherently two-dimensional structures that mediate crucial cellular processes. The LB technique provides a means to create artificial systems that mimic these natural structures under controlled laboratory conditions. One of the most prominent applications is the use of LB films as model biological membranes [48, 234, 235]. Phospholipids, cholesterol, and other lipid components of natural membranes are often amphiphilic and can readily form stable Langmuir monolayers at the air-water interface [33]. These monolayers can be studied directly or transferred onto solid supports as LB films, often composed of single or multiple lipid layers, which serve to model or mimic the structure of biological lipid bilayers, as discussed in works by Schwartz and Oliveira et al. These model systems allow researchers to investigate fundamental aspects of membrane structure [236, 237], phase behavior [238], lipid-protein interactions [239], and the effects of drugs or other molecules on membrane properties using surface-sensitive techniques [240, 49]. Techniques like surface pressure-area isotherms, spectroscopy [241, 242], microscopy, and scattering methods can be applied to characterize these artificial membranes. By varying the lipid composition or incorporating specific proteins or peptides into the LB film (either by co-spreading with the lipids before forming the Langmuir monolayer or by adsorption from the subphase beneath the monolayer), researchers can create tailored models to address specific biological questions, such as the mechanisms of membrane fusion, ion transport, or signal transduction. The LB approach offers precise control over molecular density, orientation, and composition, providing advantages over other model membrane systems like liposomes for certain types of surface-sensitive studies. Beyond fundamental membrane studies, LB films are being explored for more direct biomaterial applications. The controlled deposition of biocompatible polymers or bioactive molecules using the LB technique could be utilized in drug delivery systems [243]. While less explored compared to other applications, the potential exists to create ultrathin coatings or layered structures for controlled release applications, possibly leveraging the ordered structure to tune release kinetics.

Tissue engineering is another emerging area where the structural control offered by LB films may be beneficial. The ability to create surfaces with specific topographies and chemical functionalities at the nanoscale can influence cell adhesion, proliferation, and differentiation [244, 245, 246]. For instance, as highlighted by Oliveira et al., LB films composed of aligned nanomaterials, such as fullerene (C60) nanowhiskers, have been investigated as scaffolds for cell culture [247, 248, 249]. The LB technique allows for the controlled alignment of these nanowhiskers into a one-dimensional structure on the substrate. Studies have shown that human mesenchymal stem cells cultured on such aligned LB scaffolds exhibit guided growth along the nanowhisker direction and maintain their crucial properties of self-renewal and multipotency for extended periods [250, 251, 252, 253]. This indicates that the precisely controlled nanoscale topography provided by the LB assembly acts as an effective physical cue, influencing cell behavior and fate, which is a key goal in designing advanced scaffolds for tissue regeneration or sophisticated cell culture platforms [254, 255]. Furthermore, the incorporation of enzymes or antibodies into LB films, as discussed in the context of biosensors, also represents an application in functional biomaterials [26, 256, 257, 258]. These proteo-lipidic nanostructures can serve as platforms for studying enzyme kinetics in membrane-mimicking environments [259] or for developing bioelectronic devices where biological recognition is coupled to an electronic signal output [260, 261]. The LB technique allows for the immobilization of these biomolecules in an organized fashion, potentially enhancing their stability and functional activity compared to random immobilization methods. The development of robust and functional biomimetic LB films remains an active area of research with implications for diagnostics, therapeutics, and fundamental biological understanding [262].

## 6 Advanced Topics and Emerging Trends

The Langmuir-Blodgett (LB) technique, while rooted in early 20th-century surface science, continues to evolve, driven by the demands of modern nanotechnology and materials science [1, 5, 17]. While initial studies predominantly focused on simple amphiphilic molecules like fatty acids [6, 263], the scope of LB has significantly broadened [32, 45]. Researchers are increasingly exploring advanced materials [4, 28], sophisticated control over molecular architecture [264, 265], innovative deposition methodologies [266, 267], and integration with other fabrication techniques to unlock new functionalities and applications in emerging technological fields [43, 44].

Figure 16: Outline of nanoarchitectonics concept. Adapted from Ariga, K., 2023 [45].

This progression marks a shift from using LB films primarily as model systems to harnessing their unique capabilities for creating functional devices and complex material interfaces. The inherent precision of the LB method at the molecular level makes it an invaluable tool in the nanoarchitectonics paradigm, which involves assembling nanoscale structural units into functional materials and systems. Figure 16 visually represents this concept, illustrating how individual nanoscale components can be organized into larger, functional architectures. This paradigm is highly relevant to advanced LB film fabrication, enabling the construction of highly ordered structures from a diverse palette of building blocks, extending far beyond traditional amphiphiles. The exploration of these advanced topics and emerging trends underscores the enduring relevance and adaptability of LB technology in contemporary scientific research and technological development.

### 6.1 Novel Materials for Langmuir-Blodgett Films

The expansion of LB technology into new application domains has been largely fueled by the successful incorporation of non-traditional film-forming materials. While early work established the principles using fatty acids and other small amphiphiles, the limitations of these materials in terms of mechanical robustness and functional properties (e.g., electrical, optical) spurred investigations into alternatives. Polymers represented an early and significant advancement. Polymeric LB films can be fabricated using several strategies: (i) transferring a Langmuir film from the monomers onto the solid support, after which polymerization is realized; (ii) polymerizing monomers in situ within the Langmuir film at the air-water interface before transfer; or (iii) spreading pre-formed polymers directly to form the Langmuir film, which is then transferred. These approaches yield films with enhanced mechanical stability and diverse functionalities, suitable for applications like sensors and electronic devices developed extensively since the 1980s.

In recent years, the focus has shifted dramatically towards nanomaterials. The LB technique has proven remarkably versatile in organizing nanoscale building blocks at the air-water interface and transferring them as ordered films [1, 28, 4]. Carbon-based nanomaterials, including fullerenes, graphene, graphene oxide (GO), and carbon nanotubes (CNTs), have been successfully assembled using LB methods [268, 269, 270]. For instance, GO, owing to its amphiphilic nature arising from oxygen-containing functional groups, readily forms Langmuir films whose density and structure can be controlled via compression [271, 272]. Studies have investigated the phase transitions of GO Langmuir films using surface pressure-area isotherms and elastic modulus profiling [273]. However, correlating isotherm features directly with film morphology (e.g., wrinkles, overlaps) remains challenging for soft 2D materials like GO, primarily because the changes in elastic modulus during phase transitions can be subtle compared to those of traditional amphiphiles, often necessitating microscopic analysis for confirmation. Techniques combining modified CNTs, such as polyaniline-functionalized multi-walled carbon nanotubes (PANI@MWCNTs), with polymers have been used to create composite LB films with reduced aggregation and improved alignment, beneficial for sensor applications [205, 274]. Single-walled carbon nanotubes (SWC- NTs) have also been incorporated into polymer composites via LB, with the resulting film order depending on the SWCNT synthesis method [275, 276].

Beyond carbon nanomaterials, a wide array of inorganic and hybrid materials have been integrated into LB films. Metal nanoparticles (e.g., Au, Ag, Pt) [277, 278], semiconductor nanoparticles and quantum dots (e.g., CdSe, SnO2), and magnetic nanoparticles (e.g., Fe3O4) [279] can be assembled into monolayers or multilayers. The LB compression allows tuning of interparticle spacing, density, and arrangement, influencing collective properties like plasmon coupling in metallic nanoparticle films [280, 141, 281, 140]. Inorganic nanowires (e.g., ZnO, Si, Ge, MnO2) and nanorods (e.g., Au, BaCrO4) [282] have also been organized using LB techniques, often resulting in aligned arrays over large areas. Two-dimensional materials beyond graphene, such as black phosphorus nanosheets (BPNS) [283, 206] and molybdenum disulfide (MoS2), have been functionalized and assembled into LB films, sometimes in combination with dyes or nanoparticles, for applications in sensors and optoelectronics [284]. Metal-organic frameworks (MOFs) [285] and covalent organic frameworks (COFs) [286, 28], known for their high porosity and tunable structures, are emerging materials for LB film fabrication, offering potential in catalysis, sensing, and separation. Even complex biological molecules and structures, functionalized to possess amphiphilic character or co-spread with lipids, can be incorporated into Langmuir and LB films [261, 260].

Despite the successes, working with these novel materials presents challenges. Solubility in suitable volatile solvents can be problematic. Achieving uniform spreading at the air-water interface without significant aggregation or formation of 3D structures instead of monolayers requires careful optimization of solvents, spreading techniques [51], and subphase conditions. Furthermore, the rigidity or aggregation state of the Langmuir film can impede efficient transfer to solid substrates. Addressing these challenges often involves chemical modification of the nanomaterials (e.g., surface functionalization), using mixed solvent systems, employing co-spreading agents (like polymers or traditional amphiphiles), or developing alternative deposition protocols. The successful incorporation of this diverse range of materials significantly expands the functional capabilities of LB films, enabling applications in electronics [287], photonics, energy storage, catalysis, and biomedicine [243].

### 6.2 Advanced Control over Film Architecture

A defining characteristic and principal advantage of the LB technique is the high degree of control it offers over the structure and organization of the resulting thin films, often down to the molecular level. This control stems from the ability to manipulate the state of the precursor monolayer at the air-water interface prior to transfer. The surface pressure-area (π- A) isotherm provides critical information about the phase behavior of the monolayer during compression, allowing researchers to select specific phases (e.g., liquid-expanded, liquid-condensed, solid) with desired packing densities and molecular arrangements for transfer. By carefully controlling the surface pressure during deposition, the density and intermolecular spacing within the transferred LB film can be precisely tuned. 

This control extends to the orientation of molecules or nanoscale objects within the film. For amphiphilic molecules, the interaction with the subphase and the compression process naturally induce orientation, typically with hydrophilic headgroups towards the water and hydrophobic tails towards the air. Upon transfer, this orientation is largely preserved. For anisotropic nanomaterials like nanowires or nanorods, the compression process and the hydrodynamics during transfer can induce alignment. For example, LB deposition has been used to create highly aligned arrays of ZnO nanowires [288] and other one-dimensional nanostructures over large areas. The degree of alignment can often be quantified using imaging techniques combined with orientation analysis. Similarly, studies on SWCNT-polymer composites have shown that the LB process can lead to ordered arrangements of the nanotubes within the polymer matrix [205]. 

Furthermore, the LB technique allows for the construction of complex multilayer structures with controlled layer sequencing and thickness [73]. By repeatedly dipping the substrate through the monolayer, multilayer films can be built up layer by layer [12, 289]. Using alternating troughs with different materials or modifying the subphase between deposition steps enables the fabrication of heterostructures with precisely defined composition and architecture in the dimension perpendicular to the substrate. This layer-by-layer control is crucial for creating devices requiring specific interfacial properties or spatially varying functionalities, such as quantum wells, superlattices, or complex sensor architectures.

The LB method also provides a unique environment for controlling intermolecular interactions and self-assembly processes within the two-dimensional confinement of the air-water interface [28]. For certain molecules, particularly dyes, compression can induce the formation of specific aggregates, such as H-aggregates (face-to-face stacking, often leading to blue-shifted absorption) or J-aggregates (head-to-tail stacking, often leading to red-shifted, sharp absorption bands) [290]. The formation of these aggregates can be controlled by factors like surface pressure, subphase composition (pH, ions), and temperature [116, 90]. As a pertinent example, composite Langmuir films formed from modified black phosphorus nanosheets (BPNS) and specific dyes were prepared at the air-water interface. Upon compression and transfer, these formed LB films containing distinct H- and J-type aggregates. Crucially, these different aggregate structures exhibited distinct optical responses when exposed to acidic (HCl) and alkaline (NH3) gases, demonstrating how controlling interfacial assembly via LB can tune the functional properties of the resulting film for applications like gas sensing. This ability to direct supramolecular assembly at the interface adds another layer of control over the film’s properties [265]. The precise structural control afforded by the LB technique, encompassing packing density, molecular orientation, multilayer architecture, and directed self-assembly, remains a key advantage for fabricating highly ordered and functional thin films for advanced applications [1, 5, 17].

### 6.3 Innovations in Langmuir-Blodgett Deposition Methods

While the fundamental principles of LB deposition established by Langmuir and Blodgett remain central, ongoing research has led to innovations and modifications of the technique to address limitations, accommodate new materials, or achieve specific film structures. These advancements aim to improve film quality, expand the range of applicable materials, enhance deposition speed or area, and enable fabrication under non-standard conditions. One area of innovation involves adapting the LB technique for materials that are difficult to handle using conventional methods. For instance, highly conjugated molecules or polymers, which are often desirable for electronic applications, may exhibit strong intermolecular attractions, leading to aggregation and poor film formation at room temperature. To overcome this, a high-temperature LB method has been developed [291, 292]. By using a high-boiling-point subphase like ethylene glycol instead of water, deposition can be performed at temperatures up to or exceeding 100 ◦C. This elevated temperature can enhance molecular mobility, disrupt undesirable aggregation, and promote the formation of highly crystalline and oriented films, as demonstrated for poly[2,5-bis(3-tetradecylthiophene-2-yl)thiophene] (P3TT). Films prepared using this method exhibited significantly improved charge transport properties due to enhanced orientation and crystallinity. Another novel approach deviates from the quasi-static compression typically employed in LB troughs. The ”vortex LB” method, illustrated conceptually in Figure 17, utilizes vigorous rotational flow on the liquid surface to assist in the formation and deposition of uniform films, particularly from materials that might otherwise aggregate non-uniformly [293, 28]. This dynamic flow helps to distribute the material evenly across the interface before transfer. This technique was successfully used to create uniform carbon nanofilms from nanoring molecules spread on a rotating subphase, leading to homogeneous films even with complex molecular structures [294]. Subsequent high-temperature treatment of these films resulted in conductive, nitrogen-doped nanocarbon layers suitable for applications like fuel cells.

Figure 17: Conceptual illustration of the vortex LB method, where rotational flow in the subphase aids in the uniform distribution and assembly of film-forming materials prior to transfer onto a substrate. This dynamic approach contrasts with traditional quasi-static compression methods.

Efforts have also been directed towards scaling up the LB process for larger areas and potentially higher throughput, addressing a common criticism regarding its suitability for industrial applications. While traditional research troughs handle substrates of limited size, modifications involving trough design [295, 296], barrier systems, and automated dipping mechanisms have enabled deposition onto larger substrates, such as 3-inch or 4-inch wafers, as demonstrated in the fabrication of organic field-effect transistor

(OFET) arrays based on octadecyltrichlorosilane (ODTS) monolayers. Although true roll-to-roll LB deposition remains challenging and less developed compared to techniques like Layer-by-Layer (LbL) assembly [297, 11] or solution coating [298], the ability to achieve uniform deposition over wafer-scale areas represents a significant step towards practical applicability. The compatibility of LB with large-area fabrication is often cited as an advantage for potential applications [20, 299]. Furthermore, variations in the transfer geometry itself exist. While the vertical dipping (Langmuir-Blodgett) method is most common, horizontal transfer methods like the Langmuir-Schaefer (LS) technique, where the substrate touches the monolayer horizontally, are also widely used [291]. LS deposition is often preferred for transferring rigid monolayers or for depositing onto hydrophobic surfaces [282, 300], and it typically results in only monolayer deposition per transfer cycle. The choice between LB and LS depends on the specific material, substrate, and desired film structure. These innovations in deposition methodology demonstrate the continued refinement of the LB technique, expanding its capabilities and addressing some of its perceived limitations.

### 6.4 Emerging Technological Frontiers

The unique capabilities of LB films, particularly the precise control over structure and the ability to incorporate diverse functional materials, position them as enabling components in several emerging technological areas. While challenges related to stability and scalability persist for widespread industrial adoption, LB films serve as powerful platforms for proof-of-concept studies and niche applications. One significant area is flexible and organic electronics. The ability to deposit highly ordered films of organic semiconductors, conducting polymers, or nanomaterials onto flexible substrates using modified LB techniques is attractive for creating devices like Organic Field-Effect Transistors (OFETs) [19, 18]. For example, defect-free monolayers of ODTS transferred onto silicon wafers via LB served as high-quality dielectric layers for OFET arrays, demonstrating uniform performance over large areas. Similarly, the hightemperature LB method yielded highly oriented semiconducting polymer films with enhanced charge mobility, crucial for efficient transistor operation [292, 291]. The precise thickness control offered by LB is also beneficial for optimizing device performance in thin-film transistors and other layered electronic structures [20]. Energy storage, particularly in the context of rechargeable batteries, represents another frontier. LB methods are being explored for fabricating advanced battery components [72, 17, 5]. Nanostructured electrode materials with high surface area and controlled architecture can be prepared. For instance, nanocomposites of SnO2 nanoparticles and reduced graphene oxide (RGO) sheets were fabricated layer-by-layer using LB transfer, resulting in binder-free anodes for lithium-ion batteries with high capacity [269, 268]. Hybrid multilayers of graphene nanosheets and SWCNTs, prepared via LB, also showed promise as high-performance anodes [301, 302, 303]. Beyond electrodes, LB films can be used to create functional coatings, such as protective layers for sensitive electrode materials like lithium metal [304]. Furthermore, LB-assembled structures serve as model systems for battery diagnosis. Aligned MnO2 nanowire arrays fabricated by LB were integrated into on-chip microbatteries; the crucial alignment achieved through the LB technique enabled in situ monitoring of structural and conductivity changes during electrochemical cycling, providing valuable insights into capacity fading mechanisms and electrode degradation [305]. The historical connection between LB films and molecular electronics continues, albeit with a more nuanced perspective. While the original vision of complex molecular circuits built entirely with LB films remains largely unrealized due to fabrication challenges and stability issues, the technique is still valuable for fundamental studies and creating components for organic electronics [202, 10, 306]. LB films provide well-defined structures for investigating charge transport across molecular layers and interfaces [37, 307, 308]. They have been used to create large-area molecular electronic devices [20] and to study phenomena like rectification in metal/LB film/metal junctions [309]. The combination of LB films with nanomaterials like BPNS and dyes has shown potential for enhanced photoelectrochemical performance, relevant for light harvesting and conversion applications [206]. Advanced sensors, building upon the applications discussed previously, also benefit from novel materials and structures enabled by LB. The use of MOFs [310, 311], BPNS [206], functionalized CNTs [312], and precisely controlled nanoparticle assemblies in LB films allows for the development of highly sensitive and selective gas sensors [313, 314, 315], chemical sensors [229, 284, 204], and biosensors [26, 260, 261]. The ordered structure and high surface area achievable with LB films can enhance analyte interaction and signal transduction. For example, LB films incorporating MOFs have shown promise for detecting H2O2 with high sensitivity and stability [316]. These emerging applications highlight the adaptability of the LB technique. By integrating novel materials and leveraging precise structural control, LB films contribute to advancing technologies ranging from flexible displays and wearable electronics to next-generation batteries and sophisticated sensing platforms.

### 6.5 Synergistic Integration with Other Nanofabrication Techniques

The Langmuir-Blodgett technique, while powerful on its own, can be significantly enhanced when combined synergistically with other nanofabrication methods. This integration allows for the creation of more complex, hierarchical, or patterned structures that leverage the strengths of multiple techniques. Such hybrid approaches expand the possibilities for designing functional materials and devices beyond what can be achieved with LB alone. One common pairing is the combination of LB with Layer-by-Layer (LbL) assembly. While LB excels at creating highly ordered monolayers of often insoluble amphiphiles or nanoparticles, LbL is adept at building robust multilayer films from water-soluble species (like polyelectrolytes or charged nanoparticles) through alternating adsorption, typically driven by electrostatic interactions. These techniques can be used sequentially or complementarily. For example, an ordered base layer could be deposited by LB, followed by functional multilayers built via LbL. Alternatively, materials prepared by LB, such as reduced graphene oxide (RGO) sheets, can be incorporated into LbL-assembled structures, as seen in the fabrication of SnO2/RGO composite electrodes where both techniques were employed in alternation. This combination allows for intricate control over both in-plane order (from LB) and layer composition/thickness (from LbL). LB films can also serve as effective masks or templates for subsequent processing steps like etching. Monolayers of nanoparticles (e.g., silica spheres) assembled at the air-water interface using LB can be transferred onto a substrate to act as a lithographic mask. Subsequent reactive ion etching (RIE) can then transfer the pattern defined by the nanoparticle array into the underlying substrate or film. This approach has been used to fabricate arrays of silicon nanopillars by etching a silicon wafer masked by an LB film of SiO2 nanoparticles. A variation involved using an LB nanoparticle mask on a polyimide film, followed by RIE steps to create vertically aligned nanochannels, which were then used to host lithium metal for stabilized battery anodes. This combination of bottom-up LB assembly and top-down etching enables the creation of well-defined periodic nanostructures over large areas. Self-assembly processes, both at the air-water interface during Langmuir film formation and post-deposition, are often integral to LB-based fabrication. The LB technique itself relies on the self-assembly of molecules or particles at the interface driven by surface tension and intermolecular forces. The controlled formation of specific molecular aggregates (like H- or J-aggregates, discussed in 6.2) within Langmuir films is a prime example of directed self-assembly within the LB framework, which can be exploited for functional tuning. Furthermore, LB deposition can be combined with chemical modification or synthesis steps. As mentioned earlier, polymerization of monomers within Langmuir or LB films is a well-established hybrid approach. Post-deposition treatments, such as thermal annealing (e.g., to reduce GO in LB films) or chemical cross-linking, can be used to modify the properties or enhance the stability of LB-fabricated structures. These examples illustrate that LB is not an isolated technique but rather a versatile tool within the broader nanofabrication toolbox. By combining LB with LbL, etching, directed self-assembly, and chemical synthesis/modification, researchers can create sophisticated materials and device architectures with enhanced functionality and complexity, pushing the boundaries of nanotechnology.

## 7 Challenges and Future Directions

Despite nearly a century of development and demonstrated versatility across numerous scientific domains, the widespread practical application of Langmuir- Blodgett (LB) film technology faces several persistent challenges. Addressing these limitations while exploring new frontiers defines the future trajectory of this sophisticated thin-film fabrication technique. The inherent precision offered by LB methods in controlling molecular arrangement and film thickness remains a key driver for continued research, yet translating this control into robust, scalable, and cost-effective applications requires overcoming significant hurdles. One of the primary challenges historically associated with LB films, particularly those derived from traditional small amphiphilic molecules like fatty acids, as highlighted in reviews discussing the historical limitations of LB films derived from such materials, is their mechanical fragility and limited long-term stability [6, 5, 17]. While these films serve as excellent model systems for fundamental studies, their lack of robustness often precludes their use in demanding real-world environments. Significant efforts have been directed towards enhancing mechanical strength and stability. The incorporation of preformed polymers [7, 317] or the in situ polymerization of monomeric Langmuir films represents a major strategy to create more resilient structures [318]. Polymer LB films generally exhibit improved mechanical properties compared to their small-molecule counterparts [200]. Furthermore, the integration of nanomaterials, such as carbon nanotubes, graphene oxide sheets, or inorganic nanoparticles, into the film structure can impart enhanced mechanical integrity and functional properties [319, 274, 320]. Chemical cross-linking of molecules within the deposited layers is another approach explored to stabilize the film structure post-deposition. However, ensuring long-term stability under operational conditions, including exposure to varying temperatures, humidity, or chemical environments, remains an area requiring further investigation and material innovation [321]. The amphiphilic nature of many LB film components, particularly the long aliphatic chains essential for monolayer formation at the air-water interface, can also act as insulating barriers, impeding electrical transport perpendicular to the film plane. This limitation is particularly relevant for electronic applications requiring efficient charge injection or transport across multiple layers. Strategies to mitigate this include the design of novel amphiphiles with conductive moieties or the incorporation of ’molecular wires’, such as conjugated oligomers or polymers, intended to bridge the insulating gaps between functional layers [195, 322]. The scalability and throughput of the LB deposition process present another significant barrier to industrial adoption. The classical LB technique, involving the slow, layer-by-layer transfer of monolayers from a Langmuir trough onto a substrate, is inherently a low-throughput process. While suitable for laboratory-scale research and fabrication of specialized devices, it is often considered too slow and costly for mass production compared to alternatives like layer-by-layer (LbL) assembly or self-assembled monolayers (SAMs) [11, 323]. However, as noted by reviews comparing these techniques, neither LbL nor SAMs typically offer the same degree of precise control over molecular orientation and packing density, justifying the use of LB for applications demanding superior structural order [17, 6]. Developing novel instrumentation and methodologies for continuous or large-area LB deposition is crucial for enhancing throughput [324, 296]. Research into alternative deposition geometries or automated multi-substrate systems aims to address this challenge, potentially making LB technology more competitive for specific high-value applications where molecular precision is paramount. Compatibility with large-area substrates and integration with existing manufacturing processes are key considerations for future development. Bridging the gap between the wealth of fundamental knowledge generated through LB research and tangible practical applications remains a central goal. While LB films have been instrumental in advancing our understanding of surface science, interfacial phenomena, molecular electronics, and biomimetic systems, their transition into commercial products has been limited. The stringent requirements for film perfection, the complexity of the deposition process, and concerns about stability and cost have often favored other techniques for industrial applications. Future efforts should focus on identifying niche applications where the unique advantages of LB films—precise thickness control, defined molecular orientation, ability to create complex multilayer architectures, and compatibility with diverse materials—outweigh the associated challenges. Areas such as highly specific chemical and biological sensors [21, 325], specialized optical coatings, model systems for biological membrane studies, templates for nanostructure fabrication, and components in molecular electronic devices represent promising avenues. Demonstrating reliability, reproducibility, and cost-effectiveness in these targeted applications is essential for fostering wider adoption. The concept of nanoarchitectonics [326, 327, 328, 329], which leverages the precise assembly capabilities of techniques like LB to build functional systems from nanoscale components, provides a powerful framework for designing next-generation materials and devices. The exploration of new materials and increasingly complex architectures continues to expand the potential of LB technology. The initial focus on simple fatty acids has broadened dramatically to include polymers, proteins, dendrimers, liquid crystals, nanoparticles (metallic, semiconducting, magnetic), nanowires, carbon nanotubes, graphene, graphene oxide, metal-organic frameworks (MOFs), covalent organic frameworks (COFs), and various hybrid materials. Figure 18, for instance, showcases how LB techniques enable the precise assembly of diverse nanomaterials, such as the depicted nanocrystals and nanowires, into highly ordered close-packed monolayers suitable for applications like model catalysis or surface-enhanced Raman spectroscopy sensing. Similarly, Figure 19 illustrates the application of interfacial assembly strategies, potentially combining LB principles with layer-by-layer approaches as suggested in the caption, to structure complex materials like metal-organic frameworks (MOFs) into defined monolayers, expanding the technique far beyond traditional amphiphiles. This diversification allows

Figure 18: Selected examples of close-packed Langmuir—Blodgett monolayers of nanocrystals and nanowires: (a) Pt nanocrystal arrays use as 2D model catalysts; (b) BaCrO4 nanorods arranged into liquid crystalline patterns; (c) densely packed Ag nanowire arrays for molecular sensing using surface-enhanced Raman spectroscopy—the inset shows an area of close-packed nanowires; (d—f) superlattice architectures assembled from Ag nanocrystal building blocks of different polyhedral shapes, (d) truncated cubes, (e) cuboctahedra, and (f) octahedra. The insets in panels d—f show individual nanocrystal geometry (top), fast Fourier transform images indicating long-range order within each monolayer (middle), and close-up views of the nanocrystal unit cell (bottom). Panels a and b are TEM images, while the microscopy graphs in (c—f) are SEM images. Adapted from Tao, A., et al., 2008 [330]. for the creation of films with tailored electronic, optical, magnetic, catalytic, and biological properties. Designing amphiphilic molecules specifically for LB deposition, potentially incorporating multiple functional units, offers a route to multifunctional films. Furthermore, the ability to construct multilayer heterostructures with different materials in sequential layers, precisely controlling the composition and interface at the molecular level, is a unique strength of the LB technique, enabling the fabrication of complex organized supramolecular assemblies designed for specific functions, such as energy transfer cascades or multi-step catalytic reactions. The air-water interface itself, used for Langmuir monolayer formation, provides a unique environment for studying molecular recognition, self-assembly, and mimicking biological processes. As emphasized in recent reviews, this capability to model cell membrane interactions with drugs or proteins using Langmuir monolayers at the air-water interface is a distinct advantage unmatched by other techniques. Exploiting phenomena at this interface remains a highly promising direction, potentially leading to advancements in drug delivery, diagnostics, and fundamental biology.

Figure 19: MOF monolayers obtained by developing 5,10,15,20-tetrakis(4carboxyphenyl)porphyrinato-cobalt(II) and pyridine on a solution of CuCl2:2H2O in chloroform/methanol that is multilayered by a sequential LbL stacking procedure Adapted from Song, Jingwen, et al., 2024 [331].

Finally, the integration of computational methods, including artificial intelligence (AI) and machine learning (ML), holds significant potential for accelerating progress in LB film research and application. AI/ML algorithms can be employed for tasks such as the inverse design of novel amphiphilic molecules with desired properties, prediction of their behavior at the air-water interface, and optimization of LB deposition parameters (e.g., surface pressure, dipping speed, subphase conditions) for achieving specific film structures and functionalities. Simulations, particularly Molecular Dynamics (MD) [52] often coupled with Density Functional Theory (DFT) calculations, provide powerful tools for understanding molecular interactions, film stability, and transport properties within LB assemblies, complementing experimental characterization. AI can also assist in analyzing complex data from characterization techniques (e.g., microscopy, spectroscopy, scattering) to extract detailed structural information, perform tasks like property prediction or experimental parameter optimization, and correlate structure with film performance. This synergy between computational modeling and experimental work can guide material discovery, streamline process optimization, and ultimately facilitate the rational design of LB films for targeted applications, potentially shortening the path from fundamental research to practical implementation. The future of LB technology likely lies in leveraging its unique precision for specialized, high-value applications, continuously innovating in materials and methods, and integrating computational tools to overcome existing limitations.

## 8 Conclusion

This review has synthesized the evolution and current state of Langmuir and Langmuir-Blodgett (LB) film technology, emphasizing the foundational importance of understanding amphiphilic molecule behavior at fluid interfaces [33] and the meticulous nature of monolayer transfer techniques (LB and Langmuir-Schaefer) for constructing nanostructured films [2, 32, 6]. We have highlighted how a diverse suite of characterization tools, from surface manometry and microscopy [35, 34] to spectroscopy and scattering methods [241, 130], is essential for probing the intricate structural details, molecular orientation [109, 108], and overall quality of these nanometer-scale layers. The mastery over film formation and deposition translates directly into the ability to engineer materials with specific properties, layer by layer [11, 18].

The distinct advantages of this technology have catalyzed progress across numerous scientific frontiers. We examined how the fine-tuned assembly offered by LB methods significantly benefits sensor development, particularly for gas sensing [332, 40, 207], by enabling optimized architectures for sensitivity and selectivity. In electrochemistry, these films provide invaluable platforms for investigating interfacial electron transfer and modifying electrode functionalities. Furthermore, the unique capability of Langmuir monolayers to mimic biological interfaces makes them indispensable tools in biomimicry [33], facilitating studies of membrane biophysics [237], drug interactions [49], and the creation of sophisticated biosensors [218, 210] and biocompatible surfaces [243]. Emerging applications in energy storage [305, 319, 320] further underscore the versatility of LB techniques for engineering critical interfaces and materials. While alternative approaches like self-assembled monolayers (SAMs) and layer-by-layer (LbL) assembly present practical benefits in robustness and scalability for specific industrial uses, Langmuir and LB methods occupy a vital niche. The Langmuir technique’s unique capacity for studying dynamic interfacial phenomena, molecular recognition, and two-dimensional self-assembly in situ remains unparalleled. Concurrently, the LB method’s fidelity in creating complex, predefined molecular architectures ensures its continued relevance for fundamental research and specialized applications demanding nanoscale architectural control. These techniques are powerful enabling tools within the nanoarchitectonics paradigm, allowing the integration of diverse components—polymers, biomolecules, and nanomaterials such as graphene or nanoparticles—into functional hierarchical structures. Building upon this established significance, the future trajectory of Langmuir and Langmuir-Blodgett film research holds considerable promise, especially in areas demanding exquisite control at the molecular scale. Ongoing improvements in instrumentation, the development of novel film-forming materials, and the refinement of characterization techniques will undoubtedly expand the capabilities and applications of this technology. The synergy between LB methods and advanced nanomaterials is poised to drive the development of next-generation electronics, optoelectronics, highly specific sensors, and efficient energy systems. In the life sciences, the ability to construct sophisticated biomimetic interfaces ensures that Langmuir and LB films will remain crucial for advancing biophysical understanding, drug discovery platforms, and biomedical device engineering. Although challenges concerning large-area uniformity, defect mitigation, and industrial scalability persist, the fundamental knowledge generated through LB research and the specialized technological avenues it opens will continue to fuel innovation. The increasing integration with computational modeling, such as molecular dynamics, will further enhance predictive design capabilities. In essence, Langmuir and Langmuir-Blodgett techniques, originating from fundamental surface science explorations, remain foundational pillars in nanoscience and materials engineering, essential for advancing materials design and enabling technological breakthroughs through the controlled construction of matter at the molecular level.

# References

[1] Katsuhiko Ariga et al. “25th Anniversary Article: What Can Be Done with the Langmuir-Blodgett Method? Recent Developments and its Critical Role in Materials Science”. In: Advanced Materials 25.45 (2013), 6477–6512. issn: 1521-4095. doi: 10.1002/adma.201302283. url: http://dx.doi.org/10.1002/adma.201302283.

[2] Mar´ıa Mercedes Vel´azquez et al. “Langmuir-Blodgett Methodology: A Versatile Technique to Build 2D Material Films”. In: Two-dimensional Materials - Synthesis, Characterization and Potential Applications. InTech, 2016. isbn: 9789535125556. doi: 10.5772/63495. url: http: //dx.doi.org/10.5772/63495.

[3] Didier Jacquemain et al. “Two-Dimensional Crystallography of Amphiphilic Molecules at the Air–Water Interface”. In: Angewandte Chemie International Edition in English 31.2 (1992), 130–152. issn: 0570- 0833. doi: 10.1002/anie.199201301. url: http://dx.doi.org/ 10.1002/anie.199201301.

[4] Jin Young Park and Rigoberto C. Advincula. “Nanostructuring polymers, colloids, and nanomaterials at the air–water interface through Langmuir and Langmuir–Blodgett techniques”. In: Soft Matter 7.21 (2011), p. 9829. issn: 1744-6848. doi: 10.1039/c1sm05750b. url: http://dx.doi.org/10.1039/c1sm05750b.

[5] Wenhui Gu et al. “Recent Progress in the Applications of Langmuir–Blodgett Film Technology”. In: Nanomaterials 14.12 (2024), p. 1039. issn: 2079-4991. doi: 10.3390/nano14121039. url: http: //dx.doi.org/10.3390/nano14121039.

[6] Thi Thao Vu et al. “EVALUATION OF RESEARCH PROGRESS, TRENDS, AND APPLICATIONS OF LANGMUIR-BLODGETT FILMS OF FATTY ACIDS”. In: ChemChemTech 68.2 (2024), 6–45. issn: 0579-2991. doi: 10.6060/ivkkt.20256802.7002. url: http://dx. doi.org/10.6060/ivkkt.20256802.7002.

[7] Frank Embs et al. “Preformed polymers for Langmuir–Blodgett films– molecular concepts”. In: Advanced Materials 3.1 (1991), 25–31. issn: 1521-4095. doi: 10.1002/adma.19910030106. url: http://dx.doi. org/10.1002/adma.19910030106.

[8] Kazue Kurihara. “Langmuir-Blodgett films in advanced molecular engineering”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 123–124 (1997), 425–432. issn: 0927-7757. doi: 10. 1016/s0927- 7757(96)03831- 9. url: http://dx.doi.org/10. 1016/s0927-7757(96)03831-9.

[9] D. T. Amm et al. “Fabrication of ultrathin metal oxide films using Langmuir–Blodgett deposition”. In: Applied Physics Letters 61.5 (1992), 522–524. issn: 1077-3118. doi: 10 . 1063 / 1 . 107875. url: http://dx.doi.org/10.1063/1.107875.

[10] Harald Fuchs, Holger Ohst, and Werner Prass. “Ultrathin organic films: Molecular Architectures for advanced optical, electronic and bio-related systems”. In: Advanced Materials 3.1 (1991), 10–18. issn: 1521-4095. doi: 10.1002/adma.19910030103. url: http://dx.doi. org/10.1002/adma.19910030103.

[11] Katsuhiko Ariga et al. “Layer-by-layer Nanoarchitectonics: Invention, Innovation, and Evolution”. In: Chemistry Letters 43.1 (2013), 36–68. issn: 1348-0715. doi: 10.1246/cl.130987. url: http://dx.doi. org/10.1246/cl.130987.

[12] Gero Decher and Jong-Dal Hong. “Buildup of ultrathin multilayer films by a self-assembly process, 1 consecutive adsorption of anionic and cationic bipolar amphiphiles on charged surfaces”. In: Makromolekulare Chemie. Macromolecular Symposia 46.1 (1991), 321–327. issn: 0258-0322. doi: 10.1002/masy.19910460145. url: http:// dx.doi.org/10.1002/masy.19910460145.

[13] Dawn Y. Takamoto et al. “Stable Ordering in Langmuir-Blodgett Films”. In: Science 293.5533 (2001), 1292–1295. issn: 1095-9203. doi: 10.1126/science.1060018. url: http://dx.doi.org/10.1126/ science.1060018.

[14] J. B. Peng et al. “The structure of ultrathin Langmuir-Blodgett films of cadmium behenate”. In: The Journal of Chemical Physics 123.21 (2005). issn: 1089-7690. doi: 10.1063/1.2131067. url: http://dx. doi.org/10.1063/1.2131067.

[15] Daniel K. Schwartz. “Langmuir-Blodgett film structure”. In: Surface Science Reports 27.7 (1997), pp. 245–334. issn: 0167-5729. doi: https://doi.org/10.1016/S0167-5729(97)00003-4. url: https: //www.sciencedirect.com/science/article/pii/S0167572997000034.

[16] Jerome D. Swalen et al. “Molecular monolayers and films. A panel report for the Materials Sciences Division of the Department of Energy”. In: Langmuir 3.6 (1987), pp. 932–950. issn: 0743-7463. doi: 10.1021/ la00078a011. url: https://doi.org/10.1021/la00078a011.

[17] Wenhui Gu et al. “Recent Progress in the Applications of Langmuir–Blodgett Film Technology”. In: Nanomaterials 14.12 (2024), p. 1039. issn: 2079-4991. doi: 10.3390/nano14121039. url: http: //dx.doi.org/10.3390/nano14121039.

[18] Omar Azzaroni et al. “Field-effect transistors engineered via solutionbased layer-by-layer nanoarchitectonics”. In: Nanotechnology 34.47 (2023), p. 472001. issn: 1361-6528. doi: 10.1088/1361-6528/acef26. url: http://dx.doi.org/10.1088/1361-6528/acef26.

[19] J. Paloheimo et al. “Molecular field-effect transistors using conducting polymer Langmuir–Blodgett films”. In: Applied Physics Letters 56.12 (1990), 1157–1159. issn: 1077-3118. doi: 10.1063/1.103182. url: http://dx.doi.org/10.1063/1.103182.

[20] Luc´ıa Herrer, Santiago Mart´ın, and Pilar Cea. “Nanofabrication Techniques in Large-Area Molecular Electronic Devices”. In: Applied Sciences 10.17 (2020), p. 6064. issn: 2076-3417. doi: 10.3390/app10176064. url: http://dx.doi.org/10.3390/app10176064.

[21] Antonio Riul et al. “Nano-Assembled Films for Taste Sensor Application”. In: Artificial Organs 27.5 (2003), 469–472. issn: 1525-1594. doi: 10.1046/j.1525-1594.2003.07243.x. url: http://dx.doi. org/10.1046/j.1525-1594.2003.07243.x.

[22] C. Medina-Plaza, J.A. de Saja, and M.L. Rodriguez-Mendez. “Bioelectronic tongue based on lipidic nanostructured layers containing phenol oxidases and lutetium bisphthalocyanine for the analysis of grapes”. In: Biosensors and Bioelectronics 57 (2014), 276–283. issn: 0956-5663. doi: 10.1016/j.bios.2014.02.023. url: http://dx. doi.org/10.1016/j.bios.2014.02.023.

[23] Anerise de Barros et al. “Electrochemical sensors based on carbon nanomaterial using Langmuir–Blodgett and layer-by-layer thin films for chemical and biological analyses”. In: Electrochemical Sensors Based on Carbon Composite Materials. IOP Publishing, 2022, 12–1–12–16. doi: 10.1088/978-0-7503-5127-0ch12. url: http://dx.doi.org/ 10.1088/978-0-7503-5127-0ch12.

[24] Tommy Dam et al. “Supported Lipid Bilayers and the Study of Two- Dimensional Binding Kinetics”. In: Frontiers in Molecular Biosciences 9 (2022). issn: 2296-889X. doi: 10.3389/fmolb.2022.833123. url: http://dx.doi.org/10.3389/fmolb.2022.833123.

[25] Helmut Ringsdorf, Bernhard Schlarb, and Joachim Venzmer. “Molecular Architecture and Function of Polymeric Oriented Systems: Models for the Study of Organization, Surface Recognition, and Dynamics of Biomembranes”. In: Angewandte Chemie International Edition in English 27.1 (1988), 113–158. issn: 0570-0833. doi: 10.1002/anie. 198801131. url: http://dx.doi.org/10.1002/anie.198801131.

[26] Tetsu Tatsuma et al. “Bifunctional Langmuir-Blodgett film for enzyme immobilization and amperometric biosensor sensitization”. In: Thin Solid Films 202.1 (1991), 145–150. issn: 0040-6090. doi: 10. 1016/0040-6090(91)90550-h. url: http://dx.doi.org/10.1016/ 0040-6090(91)90550-h.

[27] A.P. Girard-Egrot, R.M. Mor´elis, and P.R. Coulet. “Bioactive nanostructure with glutamate dehydrogenase associated with LB films: protecting role of the enzyme molecules on the structural lipidic organization”. In: Thin Solid Films 292.1–2 (1997), 282–289. issn: 0040-6090.

doi: 10.1016/s0040-6090(96)08954-7. url: http://dx.doi.org/ 10.1016/s0040-6090(96)08954-7.

[28] Katsuhiko Ariga et al. “Materials nanoarchitectonics at two-dimensional liquid interfaces”. In: Beilstein Journal of Nanotechnology 10 (2019), 1559–1587. issn: 2190-4286. doi: 10.3762/bjnano.10.153. url: http://dx.doi.org/10.3762/bjnano.10.153.

[29] Katsuhiko Ariga. “Molecular Tuning Nanoarchitectonics for Molecular Recognition and Molecular Manipulation”. In: ChemNanoMat 6.6 (2020), 870–880. issn: 2199-692X. doi: 10.1002/cnma.202000137. url: http://dx.doi.org/10.1002/cnma.202000137.

[30] Makoto Komiyama et al. “Chemistry Can Make Strict and Fuzzy Controls for Bio-Systems: DNA Nanoarchitectonics and Cell-Macromolecular Nanoarchitectonics”. In: Bulletin of the Chemical Society of Japan 90.9 (2017), 967–1004. issn: 1348-0634. doi: 10.1246/bcsj.20170156. url: http://dx.doi.org/10.1246/bcsj.20170156.

[31] Tomohiro Murata et al. “Nanometer-Flat DNA-Featured Thin Films Prepared via Laser Molecular Beam Deposition under High-Vacuum for Selective Methanol Sensing”. In: Bulletin of the Chemical Society of Japan 96.1 (2022), 29–34. issn: 1348-0634. doi: 10.1246/bcsj. 20220303. url: http://dx.doi.org/10.1246/bcsj.20220303.

[32] Katsuhiko Ariga. “Don’t Forget Langmuir–Blodgett Films 2020: Interfacial Nanoarchitectonics with Molecules, Materials, and Living Objects”. In: Langmuir 36.26 (2020), 7158–7180. issn: 1520-5827. doi: 10.1021/acs.langmuir.0c01044. url: http://dx.doi.org/10. 1021/acs.langmuir.0c01044.

[33] Katsuhiko Ariga and Jonathan P. Hill. “Monolayers at air-water interfaces: from origins-of-life to nanotechnology”. In: The Chemical Record 11.4 (2011), 199–211. issn: 1528-0691. doi: 10.1002/tcr.201100004. url: http://dx.doi.org/10.1002/tcr.201100004.

[34] D. K. Schwartz, R. Viswanathan, and J. A. Zasadzinski. “Examining Langmuir-Blodgett Films with Atomic Force Microscopy”. In: Science 263.5150 (1994), 1158–1158. issn: 1095-9203. doi: 10.1126/science. 263.5150.1158. url: http://dx.doi.org/10.1126/science.263. 5150.1158.

[35] Masamichi Fujihira and Hirosuke Kawate. “Structural study of Langmuir–Blodgett films by scanning surface potential microscopy”. In: Journal of Vacuum Science amp; Technology B: Microelectronics and Nanometer Structures Processing, Measurement, and Phenomena 12.3 (1994), 1604–1608. issn: 1520-8567. doi: 10.1116/1.587242. url: http://dx.doi.org/10.1116/1.587242.

[36] Michio SUGI. “Langmuir-Blodgett films and electronics.” In: membrane 11.3 (1986), 137–146. issn: 1884-6440. doi: 10.5360/membrane. 11.137. url: http://dx.doi.org/10.5360/membrane.11.137.

[37] P.S. Vincett and G.G. Roberts. “Electrical and photoelectrical transport properties of Langmuir-Blodgett films and a discussion of possible device applications”. In: Thin Solid Films 68.1 (1980), 135–171. issn: 0040-6090. doi: 10.1016/0040-6090(80)90143-1. url: http: //dx.doi.org/10.1016/0040-6090(80)90143-1.

[38] Toyosaka Moriizumi. “Langmuir-Blodgett films as chemical sensors”. In: Thin Solid Films 160.1–2 (1988), 413–429. issn: 0040-6090. doi: 10.1016/0040-6090(88)90088-0. url: http://dx.doi.org/10. 1016/0040-6090(88)90088-0.

[39] Gabriele Giancane and Ludovico Valli. “State of art in porphyrin Langmuir–Blodgett films as chemical sensors”. In: Advances in Colloid and Interface Science 171–172 (2012), 17–35. issn: 0001-8686. doi: 10.1016/j.cis.2012.01.001. url: http://dx.doi.org/10. 1016/j.cis.2012.01.001.

[40] Sanit Malik and Chandra Charu Tripathi. “Thin Film Deposition by Langmuir Blodgett Technique for Gas Sensing Applications”. In: Journal of Surface Engineered Materials and Advanced Technology 03.03 (2013), 235–241. issn: 2161-489X. doi: 10.4236/jsemat.2013. 33031. url: http://dx.doi.org/10.4236/jsemat.2013.33031.

[41] R. H. Tredgold. Order in Thin Organic Films. Cambridge University Press, 1994. isbn: 9780511524349. doi: 10.1017/cbo9780511524349. url: http://dx.doi.org/10.1017/cbo9780511524349.

[42] D. Blaudez et al. “Characterization of Langmuir-Blodgett monolayers using polarization modulated FTIR spectroscopy”. In: Thin Solid Films 210–211 (1992), 648–651. issn: 0040-6090. doi: 10.1016/0040- 6090(92)90364- h. url: http://dx.doi.org/10.1016/0040- 6090(92)90364-h.

[43] G.G Roberts, P.S Vincett, and W.A Barlow. “Technological applications of Langmuir-Blodgett films”. In: Physics in Technology 12.2 (1981), 69–75. issn: 0305-4624. doi: 10.1088/0305-4624/12/2/i02. url: http://dx.doi.org/10.1088/0305-4624/12/2/i02.

[44] Epameinondas Leontidis. Langmuir–Blodgett Films: Sensor and Biomedical Applications and Comparisons with the Layer-by-Layer Method. 2016. doi: 10.1002/9783527698813.ch5. url: http://dx.doi.org/ 10.1002/9783527698813.ch5.

[45] Katsuhiko Ariga. “Chemistry of Materials Nanoarchitectonics for Two- Dimensional Films: Langmuir–Blodgett, Layer-by-Layer Assembly, and Newcomers”. In: Chemistry of Materials 35.14 (2023), 5233–5254. issn: 1520-5002. doi: 10.1021/acs.chemmater.3c01291. url: http: //dx.doi.org/10.1021/acs.chemmater.3c01291.

[46] Brian A. Pethica. “Experimental criteria for monolayer studies in relation to the formation of Langmuir-Blodgett multilayers”. In: Thin Solid Films 152.1–2 (1987), 3–8. issn: 0040-6090. doi: 10.1016/0040- 6090(87)90407- x. url: http://dx.doi.org/10.1016/0040- 6090(87)90407-x.

[47] Cristina Stefaniu, Gerald Brezesinski, and Helmuth M¨ohwald. “Langmuir monolayers as models to study processes at membrane surfaces”. In: Advances in Colloid and Interface Science 208 (2014), 197–213. issn: 0001-8686. doi: 10.1016/j.cis.2014.02.013. url: http: //dx.doi.org/10.1016/j.cis.2014.02.013.

[48] Cristina Stefaniu, Gerald Brezesinski, and Helmuth M¨ohwald. “Langmuir monolayers as models to study processes at membrane surfaces”. In: Advances in Colloid and Interface Science 208 (2014), 197–213. issn: 0001-8686. doi: 10.1016/j.cis.2014.02.013. url: http: //dx.doi.org/10.1016/j.cis.2014.02.013.

[49] Monika Rojewska et al. “Langmuir Monolayer Techniques for the Investigation of Model Bacterial Membranes and Antibiotic Biodegradation Mechanisms”. In: Membranes 11.9 (2021), p. 707. issn: 2077- 0375. doi: 10.3390/membranes11090707. url: http://dx.doi.org/ 10.3390/membranes11090707.

[50] Kenjiro Miyano and Toshiteru Maeda. “Langmuir trough with four movable barriers”. In: Review of Scientific Instruments 58.3 (1987), 428–435. issn: 1089-7623. doi: 10.1063/1.1139249. url: http: //dx.doi.org/10.1063/1.1139249.

[51] Matthew J. Large et al. “Understanding Solvent Spreading for Langmuir Deposition of Nanomaterial Films: A Hansen Solubility Parameter Approach”. In: Langmuir 33.51 (2017), 14766–14771. issn: 1520- 5827. doi: 10.1021/acs.langmuir.7b03867. url: http://dx.doi. org/10.1021/acs.langmuir.7b03867.

[52] James P. Bareman and Michael L. Klein. “Molecular Dynamics Simulation of A Langmuir Monolayer”. In: MRS Proceedings 237 (1991). issn: 1946-4274. doi: 10.1557/proc-237-271. url: http://dx. doi.org/10.1557/proc-237-271.

[53] Paul C. Hiemenz. “The role of van der Waals forces in surface and colloid chemistry”. In: Journal of Chemical Education 49.3 (1972), p. 164. issn: 1938-1328. doi: 10.1021/ed049p164. url: http://dx. doi.org/10.1021/ed049p164.

[54] K. S. Birdi, F. Madsen, and K. Eberth. “Determination of van der Waals forces in monolayer films of lipids amp; biopolymers. Equation of state for two-dimensional films”. In: Colloid amp; Polymer Science 272.8 (1994), 1000–1004. issn: 1435-1536. doi: 10.1007/bf00658899. url: http://dx.doi.org/10.1007/bf00658899.

[55] Joseph T. Buontempo and Frank A. Novak. “An inexpensive Wilhelmy balance for the study of Langmuir monolayers”. In: Review of Scientific Instruments 63.12 (1992), 5707–5713. issn: 1089-7623. doi: 10.1063/1.1143353. url: http://dx.doi.org/10.1063/1. 1143353.

[56] Agnes Pockels. “The Measurement of Surface Tension with the Balance”. In: Science 64.1656 (1926), 304–304. issn: 1095-9203. doi: 10.1126/science.64.1656.304.a. url: http://dx.doi.org/ 10.1126/science.64.1656.304.a.

[57] William D. Harkins, T. Fraser Young, and Edward Boyd. “The Thermodynamics of Films: Energy and Entropy of Extension and Spreading of Insoluble Monolayers”. In: The Journal of Chemical Physics 8.12 (1940), 954–965. issn: 1089-7690. doi: 10.1063/1.1750610. url: http://dx.doi.org/10.1063/1.1750610.

[58] C M Knobler and R C Desai. “Phase Transitions in Monolayers”. In: Annual Review of Physical Chemistry 43.1 (1992), 207–236. issn: 1545-1593. doi: 10.1146/annurev.pc.43.100192.001231. url: http://dx.doi.org/10.1146/annurev.pc.43.100192.001231.

[59] Vladimir M. Kaganer, Helmuth M¨ohwald, and Pulak Dutta. “Structure and phase transitions in Langmuir monolayers”. In: Reviews of Modern Physics 71.3 (1999), 779–819. issn: 1539-0756. doi: 10.1103/ revmodphys.71.779. url: http://dx.doi.org/10.1103/revmodphys. 71.779.

[60] D. G. Dervichian. “Changes of Phase and Transformations of Higher Order in Monolayers”. In: The Journal of Chemical Physics 7.10 (1939), 931–948. issn: 1089-7690. doi: 10.1063/1.1750347. url: http://dx.doi.org/10.1063/1.1750347.

[61] Brian G. Moore et al. “Phase diagram of Langmuir monolayers of pentadecanoic acid: quantitative comparison of surface pressure and fluorescence microscopy results”. In: The Journal of Physical Chemistry 94.11 (1990), 4588–4595. issn: 1541-5740. doi: 10.1021/j100374a042. url: http://dx.doi.org/10.1021/j100374a042.

[62] M. L¨osche, E. Sackmann, and H. M¨ohwald. “A Fluorescence Microscopic Study Concerning the Phase Diagram of Phospholipids”. In: Berichte der Bunsengesellschaft f¨ur physikalische Chemie 87.10 (1983), 848–852. issn: 0005-9021. doi: 10.1002/bbpc.19830871004. url: http://dx.doi.org/10.1002/bbpc.19830871004.

[63] Ka Yee C. Lee. “Collapse Mechanisms of Langmuir Monolayers”. In: Annual Review of Physical Chemistry 59.1 (2008), 771–791. issn: 1545-1593. doi: 10.1146/annurev.physchem.58.032806.104619. url: http://dx.doi.org/10.1146/annurev.physchem.58.032806. 104619.

[64] Jose Luis Fidalgo Rodriguez et al. “Phase transition beyond the monolayer collapse – The case of stearic acid spread at the air/water interface”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 623 (2021), p. 126781. issn: 0927-7757. doi: 10.1016/j. colsurfa.2021.126781. url: http://dx.doi.org/10.1016/j. colsurfa.2021.126781.

[65] William D. Harkins and L. E. Copeland. “A Superliquid in Two Dimensions and a First-Order Change in a Condensed Monolayer I. Energy, Compressibility, and Order of Phase Transformations”. In: The Journal of Chemical Physics 10.5 (1942), 272–286. issn: 1089-7690. doi: 10.1063/1.1723720. url: http://dx.doi.org/10.1063/1. 1723720.

[66] R. M. Kenn et al. “Mesophases and crystalline phases in fatty acid monolayers”. In: The Journal of Physical Chemistry 95.5 (1991), 2092–2097. issn: 1541-5740. doi: 10.1021/j100158a034. url: http://dx.doi. org/10.1021/j100158a034.

[67] R. M. Kenn et al. “Mesophases and crystalline phases in fatty acid monolayers”. In: The Journal of Physical Chemistry 95.5 (1991), 2092–2097. issn: 1541-5740. doi: 10.1021/j100158a034. url: http://dx.doi. org/10.1021/j100158a034.

[68] Jeremy Schofield and Stuart A. Rice. “Backbone ordering in amphiphile monolayers”. In: The Journal of Chemical Physics 103.13 (1995), 5792–5801. issn: 1089-7690. doi: 10.1063/1.470460. url: http://dx.doi.org/10.1063/1.470460.

[69] Salvador Ramos and Rolando Castillo. “Langmuir monolayers of C17,C19, and C21 fatty acids: Textures, phase transitions, and localized oscillations”. In: The Journal of Chemical Physics 110.14 (1999), 7021–7030. issn: 1089-7690. doi: 10.1063/1.478607. url: http://dx.doi.org/ 10.1063/1.478607.

[70] Ellis Teer et al. “Optical measurements of the phase diagrams of Langmuir monolayers of fatty acid, ester, and alcohol mixtures by Brewster-angle microscopy”. In: The Journal of Chemical Physics 106.5 (1997), 1913–1920. issn: 1089-7690. doi: 10.1063/1.473312. url: http://dx.doi.org/10.1063/1.473312.

[71] Sharon Grayer Wolf et al. “A Synchrotron X-ray Study of a Solid- Solid Phase Transition in a Two-Dimensional Crystal”. In: Science 242.4883 (1988), 1286–1290. issn: 1095-9203. doi: 10.1126/science. 242.4883.1286. url: http://dx.doi.org/10.1126/science.242. 4883.1286.

[72] Chen Fang et al. “Recent Applications of Langmuir–Blodgett Technique in Battery Research”. In: ACS Applied Materials amp; Interfaces 14.2 (2022), 2431–2439. issn: 1944-8252. doi: 10.1021/acsami. 1c19064. url: http://dx.doi.org/10.1021/acsami.1c19064.

[73] Katharine B. Blodgett. “Films Built by Depositing Successive Monomolecular Layers on a Solid Surface”. In: Journal of the American Chemical Society 57.6 (1935), 1007–1022. issn: 1520-5126. doi: 10.1021/ ja01309a011. url: http://dx.doi.org/10.1021/ja01309a011.

[74] Geoffrey J. Ashwell, Paul D. Jackson, and Wendy A. Crossland. “Noncentrosymmetry and second-harmonic generation in Z-type Langmuir–Blodgett films”. In: Nature 368.6470 (1994), 438–440. issn: 1476-4687. doi: 10.1038/368438a0. url: http://dx.doi.org/10.1038/368438a0.

[75] Geoffrey J. Ashwell, Paul D. Jackson, and Wendy A. Crossland. “Noncentrosymmetry and second-harmonic generation in Z-type Langmuir–Blodgett films”. In: Nature 368.6470 (1994), 438–440. issn: 1476-4687. doi: 10.1038/368438a0. url: http://dx.doi.org/10.1038/368438a0.

[76] J. Alexander Liddle, Yi Cui, and Paul Alivisatos. “Lithographically directed self-assembly of nanostructures”. In: Journal of Vacuum Science amp; Technology B: Microelectronics and Nanometer Structures Processing, Measurement, and Phenomena 22.6 (2004), 3409–3414. issn: 1520-8567. doi: 10.1116/1.1821572. url: http://dx.doi. org/10.1116/1.1821572.

[77] Claude L´evy-Cl´ement, Xiaodong Wang, and Patrick Pittet. “Silicon Nanowire Arrays Combining Nanosphere Lithography and Metal-Assisted Etching”. In: ECS Transactions 33.16 (2011), 15–22. issn: 1938-6737. doi: 10.1149/1.3553151. url: http://dx.doi.org/10.1149/1. 3553151.

[78] James Kurniawan et al. “Preparation and Characterization of Solid- Supported Lipid Bilayers Formed by Langmuir–Blodgett Deposition: A Tutorial”. In: Langmuir 34.51 (2018), 15622–15639. issn: 1520- 5827. doi: 10.1021/acs.langmuir.8b03504. url: http://dx.doi. org/10.1021/acs.langmuir.8b03504.

[79] Ming Li et al. “AFM Studies of Solid-Supported Lipid Bilayers Formed at a Au(111) Electrode Surface Using Vesicle Fusion and a Combination of Langmuirˆaˆ’Blodgett and Langmuirˆaˆ’Schaefer Techniques”.

In: Langmuir 24.18 (2008), 10313ˆa€“10323. issn: 1520-5827. doi: 10. 1021/la800800m. url: http://dx.doi.org/10.1021/la800800m.

[80] Nobuhiro GEMMA and Makoto AZUMA. “Analyses on the transfer process of LB films.” In: Hyomen Kagaku 11.4 (1990), 229–234. issn: 1881-4743. doi: 10.1380/jsssj.11.229. url: http://dx.doi.org/ 10.1380/jsssj.11.229.

[81] Dongmok Whang et al. “Large-Scale Hierarchical Organization of Nanowire Arrays for Integrated Nanosystems”. In: Nano Letters 3.9 (2003), 1255–1259. issn: 1530-6992. doi: 10.1021/nl0345062. url: http://dx.doi.org/10.1021/nl0345062.

[82] D. Blaudez et al. “Organization in pure and alternate deuterated cadmium arachidate monolayers on solid substrates and at the air/water interface studied by conventional and differential Fourier transform infrared spectroscopies”. In: The Journal of Chemical Physics 104.24 (1996), 9983–9993. issn: 1089-7690. doi: 10.1063/1.471726. url: http://dx.doi.org/10.1063/1.471726.

[83] M. C. Shih et al. “Structures of fatty acid monolayers transferred to glass substrates from various Langmuir monolayer phases”. In: Langmuir 9.3 (1993), 776–778. issn: 1520-5827. doi: 10.1021/la00027a028. url: http://dx.doi.org/10.1021/la00027a028.

[84] Izabela Brzozowska and Zbigniew A. Figaszewski. “The influence of pH on phosphatidylcholine monolayer at the air/aqueous solution interface”. In: Colloids and Surfaces B: Biointerfaces 27.4 (2003), 303–309. issn: 0927-7765. doi: 10.1016/s0927-7765(02)00095-4. url: http://dx.doi.org/10.1016/s0927-7765(02)00095-4.

[85] F. Pe˜nacorada et al. “Monolayers and Multilayers of Uranyl Arachidate 2. Influence of the Subphase pH on the Structure and Stability of Langmuir-Blodgett Films”. In: Langmuir 12.5 (1996), 1351–1356. issn: 1520-5827. doi: 10.1021/la950709x. url: http://dx.doi. org/10.1021/la950709x.

[86] M. C. Shih et al. “Pressure and pH dependence of the structure of a fatty acid monolayer with calcium ions in the subphase”. In: The Journal of Chemical Physics 96.2 (1992), 1556–1559. issn: 1089-7690. doi: 10.1063/1.462139. url: http://dx.doi.org/10.1063/1. 462139.

[87] Barbara Krajewska, Pawe l Wydro, and Agnieszka Kyzio l. “Chitosan as a subphase disturbant of membrane lipid monolayers. The effect of temperature at varying pH: I. DPPG”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 434 (2013), 349–358. issn: 0927-7757. doi: 10.1016/j.colsurfa.2013.03.015. url: http: //dx.doi.org/10.1016/j.colsurfa.2013.03.015.

[88] S. Bettarini et al. “Interactions between monolayers and metal ions at the water-air interface: conditions for the transferability as Langmuir- Blodgett multilayers”. In: Thin Solid Films 210–211 (1992), 42–45. issn: 0040-6090. doi: 10.1016/0040-6090(92)90163-6. url: http: //dx.doi.org/10.1016/0040-6090(92)90163-6.

[89] Mehran Yazdanian et al. “Divalent cation-stearic acid monolayer interactions at the air/water interface”. In: Langmuir 8.2 (1992), 630–636. issn: 1520-5827. doi: 10.1021/la00038a055. url: http://dx.doi. org/10.1021/la00038a055.

[90] Adrien Sthoer et al. “La3+ and Y3+ interactions with the carboxylic acid moiety at the liquid/vapour interface: identification of binding complexes, charge reversal, and detection limits.” In: (2021). doi: 10. 26434/chemrxiv- 2021- 28p74. url: http://dx.doi.org/10. 26434/chemrxiv-2021-28p74.

[91] Paula Toimil et al. “A comparative study of F-DPPC/DPPC mixed monolayers. Influence of subphase temperature on F-DPPC and DPPC monolayers”. In: Physical Chemistry Chemical Physics 12.40 (2010), p. 13323. issn: 1463-9084. doi: 10.1039/c0cp00506a. url: http: //dx.doi.org/10.1039/c0cp00506a.

[92] M M Qassime et al. “A studying of subphase temperature and dissolved ascorbic acid concentration influence on the process of Langmuir monolayer formation”. In: Journal of Physics: Conference Series 1124 (2018), p. 031010. issn: 1742-6596. doi: 10.1088/1742- 6596/1124/3/031010. url: http://dx.doi.org/10.1088/1742- 6596/1124/3/031010.

[93] E.S. Gadelmawla et al. “Roughness parameters”. In: Journal of Materials Processing Technology 123.1 (2002), 133–145. issn: 0924-0136. doi: 10.1016/s0924-0136(02)00060-2. url: http://dx.doi.org/ 10.1016/s0924-0136(02)00060-2.

[94] Irving. Langmuir. “Surface Chemistry.” In: Chemical Reviews 13.2 (1933), 147–191. issn: 1520-6890. doi: 10.1021/cr60045a001. url: http://dx.doi.org/10.1021/cr60045a001.

[95] W. D. HARKINS. “SURFACE CHEMISTRY”. In: Nature 148.3764 (1941), 743–746. issn: 1476-4687. doi: 10 . 1038 / 148743a0. url: http://dx.doi.org/10.1038/148743a0.

[96] M. J. Grundy et al. “Effect of dipping rate on alternating layer Langmuir- Blodgett film structure”. In: Langmuir 6.2 (1990), 519–521. issn: 1520-5827. doi: 10.1021/la00092a040. url: http://dx.doi.org/ 10.1021/la00092a040.

[97] IR Peterson. “Defect density in a metal-monolayer-metal cell”. In: Australian Journal of Chemistry 33.8 (1980), p. 1713. issn: 0004- 9425. doi: 10.1071/ch9801713. url: http://dx.doi.org/10. 1071/ch9801713.

[98] J.G Petrov, H Kuhn, and D M¨obius. “Three-phase contact line motion in the deposition of spread monolayers”. In: Journal of Colloid and Interface Science 73.1 (1980), 66–75. issn: 0021-9797. doi: 10.1016/ 0021-9797(80)90123-x. url: http://dx.doi.org/10.1016/0021- 9797(80)90123-x.

[99] Herman E. Ries and Hewson Swift. “Twisted double-layer ribbons and the mechanism for monolayer collapse”. In: Langmuir 3.5 (1987), 853–855. issn: 1520-5827. doi: 10.1021/la00077a048. url: http: //dx.doi.org/10.1021/la00077a048.

[100] Kaushik Das and Sarathi Kundu. “Subphase pH induced monolayer to multilayer collapse of fatty acid Salt Langmuir monolayer at lower surface pressure”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 492 (2016), 54–61. issn: 0927-7757. doi: 10 . 1016/j.colsurfa.2015.12.016. url: http://dx.doi.org/10. 1016/j.colsurfa.2015.12.016.

[101] O Albrecht et al. “Control of the homogeneity of Langmuir-Blodgett films using the deposition-induced flow in the monolayer”. In: Thin Solid Films 221.1–2 (1992), 276–280. issn: 0040-6090. doi: 10.1016/ 0040-6090(92)90827-x. url: http://dx.doi.org/10.1016/0040- 6090(92)90827-x.

[102] Kedar Joshi and James F. Gilchrist. “Effect of added surfactant on convective assembly of monosized microspheres”. In: Applied Physics Letters 116.8 (2020). issn: 1077-3118. doi: 10.1063/1.5139962. url: http://dx.doi.org/10.1063/1.5139962.

[103] Pierre Lesieur, Andr´e Barraud, and Michel Vandevyver. “Defect characterization and detection in Langmuir-Blodgett films”. In: Thin Solid Films 152.1–2 (1987), 155–164. issn: 0040-6090. doi: 10.1016/0040- 6090(87)90414- 7. url: http://dx.doi.org/10.1016/0040- 6090(87)90414-7.

[104] H. Fuchs et al. “Defect structures of Langmuir-Blodgett films investigated by scanning force microscopy”. In: Thin Solid Films 210–211 (1992), 655–658. issn: 0040-6090. doi: 10 . 1016 / 0040 - 6090(92 ) 90366- j. url: http://dx.doi.org/10.1016/0040- 6090(92) 90366-j.

[105] H. G. Hansma et al. “Imaging nanometer scale defects in Langmuir- Blodgett films with the atomic force microscope”. In: Langmuir 7.6 (1991), 1051–1054. issn: 1520-5827. doi: 10.1021/la00054a005. url: http://dx.doi.org/10.1021/la00054a005.

[106] M. Pomerantz. “Characterization of the structure of Langmuir-Blodgett films by short-wavelength radiations”. In: Thin Solid Films 152.1–2 (1987), 165–179. issn: 0040-6090. doi: 10 . 1016 / 0040 - 6090(87 ) 90415- 9. url: http://dx.doi.org/10.1016/0040- 6090(87) 90415-9.

[107] W. W. Zhao and F. J. Boerio. “Characterization of polyimide Langmuir- Blodgett films on silver using infrared, Raman and x-ray photoelectron spectroscopies”. In: Surface and Interface Analysis 26.4 (1998), 316–328. issn: 1096-9918. doi: 10.1002/(sici)1096-9918(199804) 26:4<316::aid-sia370>3.0.co;2-5. url: http://dx.doi.org/ 10.1002/(SICI)1096-9918(199804)26:4<316::AID-SIA370>3.0. CO;2-5.

[108] Junzo. Umemura et al. “Quantitative evaluation of molecular orientation in thin Langmuir-Blodgett films by FT-IR transmission and reflection-absorption spectroscopy”. In: The Journal of Physical Chemistry 94.1 (1990), 62–67. issn: 1541-5740. doi: 10.1021/j100364a009. url: http://dx.doi.org/10.1021/j100364a009.

[109] Junzo. Umemura et al. “Quantitative evaluation of molecular orientation in thin Langmuir-Blodgett films by FT-IR transmission and reflection-absorption spectroscopy”. In: The Journal of Physical Chemistry 94.1 (1990), 62–67. issn: 1541-5740. doi: 10.1021/j100364a009. url: http://dx.doi.org/10.1021/j100364a009.

[110] Elisabetta Maccioni et al. “X-ray diffraction structural analysis of Langmuir-Blodgett films using a pattern recognition approach”. In: Thin Solid Films 265.1–2 (1995), 74–83. issn: 0040-6090. doi: 10. 1016/0040-6090(95)06620-9. url: http://dx.doi.org/10.1016/ 0040-6090(95)06620-9.

[111] Yu. M. Lvov, V. I. Troitsky, and L. A. Feigin. “Structure Analysis of Langmuir-Blodgett Films with Alternating Bilayers by Means of Small-Angle X-ray Scattering and Electron Diffraction”. In: Molecular Crystals and Liquid Crystals Incorporating Nonlinear Optics 172.1 (1989), 89–97. issn: 1044-1859. doi: 10.1080/00268948908042154. url: http://dx.doi.org/10.1080/00268948908042154.

[112] J.K. Basu and M.K. Sanyal. “Ordering and growth of Langmuir–Blodgett films: X-ray scattering studies”. In: Physics Reports 363.1 (2002), 1–84. issn: 0370-1573. doi: 10 . 1016 / s0370 - 1573(01 ) 00083 - 7. url: http://dx.doi.org/10.1016/s0370-1573(01)00083-7.

[113] E. Meyer et al. “Molecular-resolution images of Langmuir–Blodgett films using atomic force microscopy”. In: Nature 349.6308 (1991), 398–400. issn: 1476-4687. doi: 10.1038/349398a0. url: http:// dx.doi.org/10.1038/349398a0.

[114] E. Meyer et al. “Molecular-resolution images of Langmuir–Blodgett films using atomic force microscopy”. In: Nature 349.6308 (1991), 398–400. issn: 1476-4687. doi: 10.1038/349398a0. url: http:// dx.doi.org/10.1038/349398a0.

[115] Barbara M. Goettgens et al. “Molecular order in polymerizable Langmuir- Blodgett films probed by microfluorescence and scanning force microscopy”. In: Langmuir 8.7 (1992), 1768–1774. issn: 1520-5827. doi: 10 . 1021 / la00043a014. url: http : / / dx . doi . org / 10 . 1021 / la00043a014.

[116] Th. Geue et al. “Investigations of pH-dependent domain structure of lead arachidate Langmuir-Blodgett films by means of x-ray specular and diffuse scattering and atomic force microscopy”. In: The Journal of Chemical Physics 110.16 (1999), 8104–8111. issn: 1089-7690. doi: 10.1063/1.478713. url: http://dx.doi.org/10.1063/1.478713.

[117] Jack Y. Josefowicz et al. “Structure of Langmuir-Blodgett Films of Disk-Shaped Molecules Determined by Atomic Force Microscopy”. In: Science 260.5106 (1993), 323–326. issn: 1095-9203. doi: 10.1126/ science.260.5106.323. url: http://dx.doi.org/10.1126/ science.260.5106.323.

[118] L. Wolthaus et al. “Structural investigation of dipping lines in Langmuir- Blodgett films by scanning force microscopy”. In: Thin Solid Films 242.1–2 (1994), 170–173. issn: 0040-6090. doi: 10.1016/0040-6090(94) 90523- 1. url: http://dx.doi.org/10.1016/0040- 6090(94) 90523-1.

[119] Fumiko Kimura, Junzo Umemura, and Tohru Takenaka. “FTIR-ATR studies on Langmuir-Blodgett films of stearic acid with 1-9 monolayers”. In: Langmuir 2.1 (1986), pp. 96–101. issn: 0743-7463. doi: 10. 1021/la00067a017. url: https://doi.org/10.1021/la00067a017.

[120] Fumiko Kimura, Junzo Umemura, and Tohru Takenaka. “FTIR-ATR studies on Langmuir-Blodgett films of stearic acid with 1-9 monolayers”. In: Langmuir 2.1 (1986), 96–101. issn: 1520-5827. doi: 10.1021/ la00067a017. url: http://dx.doi.org/10.1021/la00067a017.

[121] Katsunori ONO et al. “3028 Study on surface energy of ultrathin film: Evaluation by using stearic acid LB film on glass substrate”. In: The proceedings of the JSME annual meeting 2007.7.0 (2007), 251–252. issn: 2433-1325. doi: 10.1299/jsmemecjo.2007.7.0_251. url: http://dx.doi.org/10.1299/jsmemecjo.2007.7.0_251.

[122] Phillip Sawunyama et al. “Photodecomposition of a Langmuir`a´ıBlodgett Film of Stearic Acid on TiO2 Film Observed by in Situ Atomic Force Microscopy and FT-IR”. In: The Journal of Physical Chemistry B 101.51 (1997), 11000¨A`ı11003. issn: 1520-5207. doi: 10.1021/jp9730095. url: http://dx.doi.org/10.1021/jp9730095.

[123] Takeshi Hasegawa, Junzo Umemura, and Tohru Takenaka. “Fourier transform infrared metal overlayer attenuated total reflection spectra of Langmuir-Blodgett films of 12-hydroxystearic acid and its cadmium salt”. In: Thin Solid Films 210–211 (1992), 583–585. issn: 0040-6090. doi: 10.1016/0040-6090(92)90347-e. url: http://dx.doi.org/ 10.1016/0040-6090(92)90347-e.

[124] Richard A. Dluhy, Norman A. Wright, and Peter R. Griffiths. “In Situ Measurement of the FT-IR Spectra of Phospholipid Monolayers at the Air/Water Interface”. In: Applied Spectroscopy 42.1 (1988), 138–141. issn: 1943-3530. doi: 10.1366/0003702884428680. url: http://dx.doi.org/10.1366/0003702884428680.

[125] Yasushi Koyama et al. “The relation between the crystal axes and the dipping direction of built-up films of octadecanoic acid as revealed by polarized infrared transmission spectroscopy”. In: Journal of Colloid and Interface Science 61.3 (1977), 438–445. issn: 0021-9797. doi: 10. 1016/0021-9797(77)90462-3. url: http://dx.doi.org/10.1016/ 0021-9797(77)90462-3.

[126] Pierre-Alain Chollet, Jean Messier, and Charles Rosilio. “Infrared determination of the orientation of molecules in stearamide monolayers”. In: The Journal of Chemical Physics 64.3 (1976), 1042–1050. issn: 1089-7690. doi: 10.1063/1.432313. url: http://dx.doi.org/10. 1063/1.432313.

[127] H. Sakai and J. Umemura. “Molecular Orientation in Langmuir Films of 12-Hydroxystearic Acid Studied by Infrared External-Reflection Spectroscopy”. In: Langmuir 14.21 (1998), 6249–6255. issn: 1520- 5827. doi: 10.1021/la971016e. url: http://dx.doi.org/10. 1021/la971016e.

[128] F.J Boerio and S.L Chen. “Infrared spectra of adsorbed films on metal mirrors”. In: Journal of Colloid and Interface Science 73.1 (1980), 176–185. issn: 0021-9797. doi: 10.1016/0021-9797(80)90134-4. url: http://dx.doi.org/10.1016/0021-9797(80)90134-4.

[129] J.F. Rabolt et al. “Molecular Orientation in thin Monolayer Films by Infrared Spectroscopy”. In: Vibrations at Surfaces, Proceedings of the Third International Conference. Elsevier, 1983, 29–34. doi: 10.1016/ s0167- 2991(09)61093- 4. url: http://dx.doi.org/10.1016/ s0167-2991(09)61093-4.

[130] J. F. Rabolt et al. “Anisotropic orientation in molecular monolayers by infrared spectroscopy”. In: The Journal of Chemical Physics 78.2 (1983), 946–952. issn: 1089-7690. doi: 10 . 1063 / 1 . 444799. url: http://dx.doi.org/10.1063/1.444799.

[131] Tatsuo Higashiyama and Tohru Takenaka. “Infrared attenuated total reflection spectra of adsorbed layers at the interface between a germanium electrode and an aqueous solution of sodium laurate”. In: The Journal of Physical Chemistry 78.9 (1974), 941–947. issn: 1541-5740. doi: 10.1021/j100602a016. url: http://dx.doi.org/10.1021/ j100602a016.

[132] Tohru Takenaka et al. “Studies on built-up films by means of the polarized infrared ATR spectrum I.” In: Journal of Colloid and Interface Science 35.3 (1971), 395–402. issn: 0021-9797. doi: 10.1016/0021- 9797(71)90138- x. url: http://dx.doi.org/10.1016/0021- 9797(71)90138-x.

[133] Junzo Umemura et al. “Orientation evaluation of polyion complex Langmuir-Blodgett films by Fourier transform IR transmission and reflection-absorption spectroscopy”. In: Thin Solid Films 178.1–2 (1989), 281–287. issn: 0040-6090. doi: 10.1016/0040-6090(89)90313-1. url: http://dx.doi.org/10.1016/0040-6090(89)90313-1.

[134] Alexander Michailov, Alexey Povolotskiy, and Vladimir Kuzmin. “Fourparameter model of thin surface layer contribution to reflectanceabsorbance spectroscopy and ellipsometry”. In: Optics Express 32.4 (2024), p. 6619. issn: 1094-4087. doi: 10.1364/oe.514646. url: http://dx.doi.org/10.1364/oe.514646.

[135] Takeshi Kawai et al. “FT-IR External Reflection Spectroscopy Study on Photochromic Monolayers at the Air-Water Interface”. In: Chemistry Letters 28.5 (1999), 375–376. issn: 1348-0715. doi: 10.1246/ cl.1999.375. url: http://dx.doi.org/10.1246/cl.1999.375.

[136] Luciano Caseli et al. “Investigation of the Conformational Changes of a Conducting Polymer in Gas Sensor Active Layers by Means of Polarization-Modulation Infrared Reflection Absorption Spectroscopy (PM-IRRAS).” In: Langmuir 29.8 (2013), 2640–2645. issn: 1520-5827. doi: 10.1021/la3050797. url: http://dx.doi.org/10.1021/ la3050797.

[137] Carol R. Flach, Arne Gericke, and Richard Mendelsohn. “Quantitative Determination of Molecular Chain Tilt Angles in Monolayer Films at the Air/Water Interface: Infrared Reflection/Absorption Spectroscopy of Behenic Acid Methyl Ester”. In: The Journal of Physical Chemistry B 101.1 (1997), 58–65. issn: 1520-5207. doi: 10.1021/jp962288d. url: http://dx.doi.org/10.1021/jp962288d.

[138] Hin Chu et al. “Surface Enhanced Raman Scattering Substrates Made by Oblique Angle Deposition: Methods and Applications”. In: Coatings 7.2 (2017), p. 26. issn: 2079-6412. doi: 10.3390/coatings7020026. url: http://dx.doi.org/10.3390/coatings7020026.

[139] Christy L. Haynes et al. “Surface-enhanced Raman sensors: early history and the development of sensors for quantitative biowarfare agent and glucose detection”. In: Journal of Raman Spectroscopy 36.6–7 (2005), 471–484. issn: 1097-4555. doi: 10 . 1002 / jrs . 1376. url: http://dx.doi.org/10.1002/jrs.1376.

[140] Somsubhra Saha, Manash Ghosh, and Joydeep Chowdhury. “Infused self-assembly on Langmuir–Blodgett Film: Fabrication of highly efficient SERS active substrates with controlled plasmonic aggregates”. In: Journal of Raman Spectroscopy 50.3 (2018), 330–344. issn: 1097- 4555. doi: 10.1002/jrs.5529. url: http://dx.doi.org/10.1002/ jrs.5529.

[141] Somsubhra Saha et al. “Self-assembly of silver nanocolloids in the Langmuir–Blodgett Film of stearic acid: Evidence of an efficient SERS sensing platform”. In: Journal of Raman Spectroscopy 47.2 (2015), 168–176. issn: 1097-4555. doi: 10.1002/jrs.4771. url: http://dx. doi.org/10.1002/jrs.4771.

[142] R. Griffith Freeman et al. “Self-Assembled Metal Colloid Monolayers: An Approach to SERS Substrates”. In: Science 267.5204 (1995), 1629–1632. issn: 1095-9203. doi: 10.1126/science.267.5204.1629. url: http://dx.doi.org/10.1126/science.267.5204.1629.

[143] J. Alan Creighton and Desmond G. Eadon. “Ultraviolet–visible absorption spectra of the colloidal metallic elements”. In: J. Chem. Soc., Faraday Trans. 87.24 (1991), 3881–3891. issn: 1364-5455. doi: 10 . 1039 / ft9918703881. url: http : / / dx . doi . org / 10 . 1039 / ft9918703881.

[144] Andreas Klamt. “Calculation of UV/Vis Spectra in Solution”. In: The Journal of Physical Chemistry 100.9 (1996), 3349–3353. issn: 1541- 5740. doi: 10.1021/jp950607f. url: http://dx.doi.org/10.1021/ jp950607f.

[145] Zhao Qing-nan et al. “UV-vis and photoluminescent spectra of TiO2 films”. In: Journal of Wuhan University of Technology-Mater. Sci. Ed. 18.3 (2003), 36–39. issn: 1993-0437. doi: 10.1007/bf02838454. url: http://dx.doi.org/10.1007/bf02838454.

[146] Maria Rosaria di Nunzio et al. “Interrogating the Behaviour of a Styryl Dye Interacting with a Mesoscopic 2D-MOF and Its Luminescent Vapochromic Sensing”. In: International Journal of Molecular Sciences 23.1 (2021), p. 330. issn: 1422-0067. doi: 10.3390/ ijms23010330. url: http://dx.doi.org/10.3390/ijms23010330.

[147] Miharu Eguchi et al. “Adsorchromism: Molecular Nanoarchitectonics at 2D Nanosheets—Old Chemistry for Advanced Chromism”. In: Advanced Science 8.14 (2021). issn: 2198-3844. doi: 10.1002/advs. 202100539. url: http://dx.doi.org/10.1002/advs.202100539.

[148] Suqian Ma et al. “Organic molecular aggregates: From aggregation structure to emission property”. In: Aggregate 2.4 (2021). issn: 2692- 4560. doi: 10.1002/agt2.96. url: http://dx.doi.org/10.1002/ agt2.96.

[149] Xing Feng et al. “Aggregation behaviour of pyrene-based luminescent materials, from molecular design and optical properties to application”. In: Chemical Society Reviews 52.19 (2023), 6715–6753. issn: 1460-4744. doi: 10.1039/d3cs00251a. url: http://dx.doi.org/ 10.1039/d3cs00251a.

[150] Guilherme Nu˜nez Jaroque, Patr´ıcia Sartorelli, and Luciano Caseli. “Interfacial vibrational spectroscopy and Brewster angle microscopy distinguishing the interaction of terpineol in cell membrane models at the air-water interface”. In: Biophysical Chemistry 246 (2019), 1–7. issn: 0301-4622. doi: 10.1016/j.bpc.2018.12.003. url: http: //dx.doi.org/10.1016/j.bpc.2018.12.003.

[151] B. E. Warren. “X-Ray Diffraction Methods”. In: Journal of Applied Physics 12.5 (1941), 375–384. issn: 1089-7550. doi: 10 . 1063 / 1 . 1712915. url: http://dx.doi.org/10.1063/1.1712915.

[152] Yuji Sasanuma et al. “Characterization of long-periodic layered structures by X-ray diffraction II: Lattice distortion of Langmuir-Blodgett films of lead stearate”. In: Thin Solid Films 190.2 (1990), 325–334. issn: 0040-6090. doi: 10.1016/0040-6090(89)90922-x. url: http: //dx.doi.org/10.1016/0040-6090(89)90922-x.

[153] H. J. Merle, Y. M. Lvov, and I. R. Peterson. “X-ray study of LB multilayers of cadmium soaps in the vicinity of the break up point”. In: Makromolekulare Chemie. Macromolecular Symposia 46.1 (1991), 271–275. issn: 0258-0322. doi: 10.1002/masy.19910460137. url: http://dx.doi.org/10.1002/masy.19910460137.

[154] Clifford Holley and Seymour Bernstein. “X-Ray Diffraction by a Film of Counted Molecular Layers”. In: Physical Review 49.5 (1936), 403–403. issn: 0031-899X. doi: 10.1103/physrev.49.403.2. url: http: //dx.doi.org/10.1103/physrev.49.403.2.

[155] M. POMERANTZ and ARMIN SEGM¨ULLER. “HIGH RESOLU- TION X-RAY DIFFRACTION FROM SMALL NUMBERS OF LANG- MUIR–BLODGETT LAYERS OF MANGANESE STEARATE”. In: Langmuir–Blodgett Films. Elsevier, 1980, 33–45. isbn: 9780444419019. doi: 10.1016/b978-0-444-41901-9.50010-0. url: http://dx. doi.org/10.1016/b978-0-444-41901-9.50010-0.

[156] Tae Joo Shin and Hoichang Yang. “Grazing Incidence X-Ray Diffraction (GIXD)”. In: Organic Field-Effect Transistors. CRC Press, 2018, 253–276. isbn: 9781315221687. doi: 10 . 1201 / 9781420008012 - 8. url: http://dx.doi.org/10.1201/9781420008012-8.

[157] C. Boehm et al. “Packing Characteristics of Crystalline Monolayers of Fatty Acid Salts, at the Air-Solution Interface, Studied by Grazing Incidence X-ray Diffraction”. In: Langmuir 10.3 (1994), 830–836. issn: 1520-5827. doi: 10.1021/la00015a038. url: http://dx.doi.org/ 10.1021/la00015a038.

[158] Kristian Kjaer. “Some simple ideas on X-ray reflection and grazingincidence diffraction from thin surfactant films”. In: Physica B: Condensed Matter 198.1–3 (1994), 100–109. issn: 0921-4526. doi: 10. 1016/0921-4526(94)90137-6. url: http://dx.doi.org/10.1016/ 0921-4526(94)90137-6.

[159] Jens Als-Nielsen et al. “Principles and applications of grazing incidence X-ray and neutron scattering from ordered molecular monolayers at the air-water interface”. In: Physics Reports 246.5 (1994), 251–313. issn: 0370-1573. doi: 10.1016/0370-1573(94)90046-9. url: http://dx.doi.org/10.1016/0370-1573(94)90046-9.

[160] Bruno Berge, Pierre-Fran¸cois Lenne, and Anne Renault. “X-ray grazing incidence diffraction on monolayers at the surface of water”. In: Current Opinion in Colloid amp; Interface Science 3.3 (1998), 321–326. issn: 1359-0294. doi: 10.1016/s1359-0294(98)80079-4. url: http: //dx.doi.org/10.1016/s1359-0294(98)80079-4.

[161] Nobutaka Shioya et al. “Multiple-angle incidence resolution spectrometry: applications in nanoarchitectonics and applied physics”. In: Japanese Journal of Applied Physics 63.6 (2024), p. 060102. issn: 1347-4065. doi: 10.35848/1347-4065/ad4ad8. url: http://dx.doi.org/10. 35848/1347-4065/ad4ad8.

[162] Hikmet Sezen and Sefik Suzer. “XPS for chemical- and charge-sensitive analyses”. In: Thin Solid Films 534 (2013), 1–11. issn: 0040-6090. doi: 10.1016/j.tsf.2013.02.002. url: http://dx.doi.org/10.1016/ j.tsf.2013.02.002.

[163] Kazue Kurihara et al. “Elemental Analysis of Langmuir-Blodgett Films by X-ray Photoelectron Spectroscopy”. In: Langmuir 11.4 (1995), 1408–1411. issn: 1520-5827. doi: 10.1021/la00004a057. url: http: //dx.doi.org/10.1021/la00004a057.

[164] Adrian Gainar et al. “NEXAFS Sensitivity to Bond Lengths in Complex Molecular Materials: A Study of Crystalline Saccharides”. In: The Journal of Physical Chemistry B 119.45 (2015), 14373–14381. issn: 1520-5207. doi: 10 . 1021 / acs . jpcb . 5b07159. url: http : //dx.doi.org/10.1021/acs.jpcb.5b07159.

[165] Theyencheri Narayanan and Oleg Konovalov. “Synchrotron Scattering Methods for Nanomaterials and Soft Matter Research”. In: Materials 13.3 (2020), p. 752. issn: 1996-1944. doi: 10.3390/ma13030752. url: http://dx.doi.org/10.3390/ma13030752.

[166] J.P. Rabe et al. “Near-edge X-ray absorption fine structure studies of oriented molecular chains in polyethylene and Langmuir-Blodgett monolayers on Si(111)”. In: Thin Solid Films 159.1–2 (1988), 275–283.

issn: 0040-6090. doi: 10.1016/0040-6090(88)90639-6. url: http: //dx.doi.org/10.1016/0040-6090(88)90639-6.

[167] V. Klechkovskaya et al. “Comparative analysis of high energy electron diffraction patterns from LB films of Cd- and Pb-stearates”. In: Thin Solid Films 284–285 (1996), 208–210. issn: 0040-6090. doi: 10.1016/ s0040- 6090(95)08307- 3. url: http://dx.doi.org/10.1016/ s0040-6090(95)08307-3.

[168] A Fischer and E Sackmann. “Electron microscopy and electron diffraction study of coexisting phases of pure and mixed monolayers transferred onto solid substrates”. In: Journal of Colloid and Interface Science 112.1 (1986), 1–14. issn: 0021-9797. doi: 10.1016/0021- 9797(86)90064- 0. url: http://dx.doi.org/10.1016/0021- 9797(86)90064-0.

[169] Keith J. Stine. Brewster Angle Microscopy. 2012. doi: 10 . 1002 / 9780470661345 . smc040. url: http : / / dx . doi . org / 10 . 1002 / 9780470661345.smc040.

[170] S. H´enon and J. Meunier. “Microscope at the Brewster angle: Direct observation of first-order phase transitions in monolayers”. In: Review of Scientific Instruments 62.4 (1991), 936–939. issn: 1089-7623. doi: 10.1063/1.1142032. url: http://dx.doi.org/10.1063/1. 1142032.

[171] Dirk Honig, Gernot A. Overbeck, and Dietmar Mobius. “Morphology of pentadecanoic acid monolayers at the air/water interface studied by BAM”. In: Advanced Materials 4.6 (1992), 419–424. issn: 1521- 4095. doi: 10.1002/adma.19920040610. url: http://dx.doi.org/ 10.1002/adma.19920040610.

[172] U. Gehlert, S. Siegel, and D. Vollhardt. “Direct visualization of monolayer structures with a brewster angle microscope”. In: Trends in Colloid and Interface Science VII. Steinkopff, 247–247. isbn: 9783798516762. doi: 10.1007/bfb0118534. url: http://dx.doi.org/10.1007/ bfb0118534.

[173] R Peters and K Beck. “Translational diffusion in phospholipid monolayers measured by fluorescence microphotolysis.” In: Proceedings of the National Academy of Sciences 80.23 (1983), 7183–7187. issn: 1091- 6490. doi: 10.1073/pnas.80.23.7183. url: http://dx.doi.org/ 10.1073/pnas.80.23.7183.

[174] Mitsumasa IWAMOTO, Masaaki SUZUKI, and Taro HINO. “Ellipsometoric study on LB films.” In: SHINKU 28.9 (1985), 693–700. issn: 1880-9413. doi: 10.3131/jvsj.28.693. url: http://dx.doi. org/10.3131/jvsj.28.693.

[175] H. Knobloch, F. Pe˜nacorada, and L. Brehmer. “Ellipsometric studies on uranyl arachidate Langmuir-Blodgett films”. In: Thin Solid Films 295.1–2 (1997), 210–213. issn: 0040-6090. doi: 10 . 1016 / s0040 - 6090(96)09401- 1. url: http://dx.doi.org/10.1016/s0040- 6090(96)09401-1.

[176] B. Lecourt, D. Blaudez, and J.M. Turlet. “Anisotropy in Langmuir–Blodgett films studied by generalized spectroscopic ellipsometry”. In: Thin Solid Films 313–314 (1998), 790–794. issn: 0040-6090. doi: 10 . 1016 / s0040- 6090(97)00996- 6. url: http://dx.doi.org/10.1016/ s0040-6090(97)00996-6.

[177] B. Drevillon and R. Benferhat. “Infrared ellipsometry study of the vibrational properties and the growth of hydrogenated amorphous silicon ultrathin films”. In: Journal of Applied Physics 63.10 (1988), 5088–5091. issn: 1089-7550. doi: 10.1063/1.340408. url: http: //dx.doi.org/10.1063/1.340408.

[178] Xiao-Lin Zhou and Sow-Hsin Chen. “Theoretical foundation of Xray and neutron reflectometry”. In: Physics Reports 257.4–5 (1995), 223–348. issn: 0370-1573. doi: 10.1016/0370-1573(94)00110-o. url: http://dx.doi.org/10.1016/0370-1573(94)00110-o.

[179] A. Gibaud, M. S. Chebil, and T. Beuvier. “X-Ray Reflectivity”. In: Surface Science Techniques. Springer Berlin Heidelberg, 2013, 191–216. isbn: 9783642342431. doi: 10.1007/978-3-642-34243-1_7. url: http://dx.doi.org/10.1007/978-3-642-34243-1_7.

[180] Jielong Su et al. “Smooth deuterated cellulose films for the visualisation of adsorbed bio-macromolecules”. In: Scientific Reports 6.1 (2016). issn: 2045-2322. doi: 10.1038/srep36119. url: http://dx. doi.org/10.1038/srep36119.

[181] Richard A. Campbell et al. “Structure of surfactant and phospholipid monolayers at the air/water interface modeled from neutron reflectivity data”. In: Journal of Colloid and Interface Science 531 (2018), 98–108. issn: 0021-9797. doi: 10.1016/j.jcis.2018.07.022. url: http://dx.doi.org/10.1016/j.jcis.2018.07.022.

[182] N. Dent et al. “X-ray and neutron scattering from spread monolayers and lb films”. In: Journal de Chimie Physique 85 (1988), 1003–1008. issn: 0021-7689. doi: 10.1051/jcp/1988851003. url: http://dx. doi.org/10.1051/jcp/1988851003.

[183] J Penfold and R K Thomas. “The application of the specular reflection of neutrons to the study of surfaces and interfaces”. In: Journal of Physics: Condensed Matter 2.6 (1990), 1369–1412. issn: 1361-648X. doi: 10.1088/0953-8984/2/6/001. url: http://dx.doi.org/10. 1088/0953-8984/2/6/001.

[184] I. R. Girling et al. “Second-harmonic generation in mixed hemicyanine: fatty-acid Langmuir–Blodgett monolayers”. In: Journal of the Optical Society of America B 4.6 (1987), p. 950. issn: 1520-8540. doi: 10.1364/josab.4.000950. url: http://dx.doi.org/10.1364/ josab.4.000950.

[185] G. J. Ashwell et al. “Improved second-harmonic generation from Langmuir–Blodgett films of hemicyanine dyes”. In: Nature 357.6377 (1992), 393–395. issn: 1476-4687. doi: 10.1038/357393a0. url: http://dx. doi.org/10.1038/357393a0.

[186] G. J. Ashwell et al. “Improved second-harmonic generation from Langmuir–Blodgett films of hemicyanine dyes”. In: Nature 357.6377 (1992), 393–395. issn: 1476-4687. doi: 10.1038/357393a0. url: http://dx. doi.org/10.1038/357393a0.

[187] Y. R. Shen. “Surface properties probed by second-harmonic and sumfrequency generation”. In: Nature 337.6207 (1989), 519–525. issn: 1476-4687. doi: 10.1038/337519a0. url: http://dx.doi.org/ 10.1038/337519a0.

[188] Y.R Shen. “Surfaces probed by nonlinear optics”. In: Surface Science 299–300 (1994), 551–562. issn: 0039-6028. doi: 10.1016/0039- 6028(94)90681- 5. url: http://dx.doi.org/10.1016/0039- 6028(94)90681-5.

[189] X. Zhuang et al. “Mapping molecular orientation and conformation at interfaces by surface nonlinear optics”. In: Physical Review B 59.19 (1999), 12632–12640. issn: 1095-3795. doi: 10.1103/physrevb.59. 12632. url: http://dx.doi.org/10.1103/physrevb.59.12632.

[190] A. Laschewsky et al. “Amphiphilic dyes for NLO in LB-films”. In: Makromolekulare Chemie. Macromolecular Symposia 46.1 (1991), 205–210. issn: 0258-0322. doi: 10.1002/masy.19910460126. url: http://dx. doi.org/10.1002/masy.19910460126.

[191] F. Kajzar et al. “Optical third-harmonic generation from Langmuir- Blodgett merocyanine dye thin films”. In: Electronics Letters 22.23 (1986), 1230–1231. issn: 1350-911X. doi: 10.1049/el:19860843. url: http://dx.doi.org/10.1049/el:19860843.

[192] X. D. Zhu, Hajo Suhr, and Y. R. Shen. “Surface vibrational spectroscopy by infrared-visible sum frequency generation”. In: Physical Review B 35.6 (1987), 3047–3050. issn: 0163-1829. doi: 10.1103/ physrevb.35.3047. url: http://dx.doi.org/10.1103/physrevb. 35.3047.

[193] P. Guyot-Sionnest, J. H. Hunt, and Y. R. Shen. “Sum-frequency vibrational spectroscopy of a Langmuir film: Study of molecular orientation of a two-dimensional system”. In: Physical Review Letters 59.14 (1987), 1597–1600. issn: 0031-9007. doi: 10.1103/physrevlett.59. 1597. url: http://dx.doi.org/10.1103/physrevlett.59.1597.

[194] Diogo Volpati et al. “Vibrational spectroscopy for probing molecularlevel interactions in organic films mimicking biointerfaces”. In: Advances in Colloid and Interface Science 207 (2014), 199–215. issn: 0001-8686. doi: 10.1016/j.cis.2014.01.014. url: http://dx. doi.org/10.1016/j.cis.2014.01.014.

[195] Rebeca da Rocha Rodrigues et al. “Conjugated polymers as Langmuir and Langmuir-Blodgett films: Challenges and applications in nanostructured devices”. In: Advances in Colloid and Interface Science 285 (2020), p. 102277. issn: 0001-8686. doi: 10 . 1016 / j . cis . 2020 . 102277. url: http://dx.doi.org/10.1016/j.cis.2020.102277.

[196] Thiago E. Goto et al. “Langmuir–Blodgett films based on poly(pphenylene vinylene) and protein-stabilised palladium nanoparticles: Implications in luminescent and conducting properties”. In: Thin Solid Films 540 (2013), 202–207. issn: 0040-6090. doi: 10.1016/j.tsf. 2013.05.106. url: http://dx.doi.org/10.1016/j.tsf.2013.05. 106.

[197] Guofeng Xu, Zhenan Bao, and John T. Groves. “Langmuir-Blodgett Films of Regioregular Poly(3-hexylthiophene) as Field-Effect Transistors”. In: Langmuir 16.4 (2000), 1834¨A`ı1841. issn: 1520-5827. doi: 10.1021/la9904455. url: http://dx.doi.org/10.1021/la9904455.

[198] Masahiro Rikukawa et al. “Electrical properties of conductive Langmuir- Blodgett films comprised of head-to-tail poly (3-hexylthiophene)”. In: Thin Solid Films 284–285 (1996), 636–639. issn: 0040-6090. doi: 10. 1016/s0040- 6090(95)08409- 6. url: http://dx.doi.org/10. 1016/s0040-6090(95)08409-6.

[199] R. Shanley et al. “MIS hydrogen sensors containing LB film insulator layers”. In: Sensors and Actuators B: Chemical 2.1 (1990), 57–62. issn: 0925-4005. doi: 10.1016/0925-4005(90)80009-o. url: http: //dx.doi.org/10.1016/0925-4005(90)80009-o.

[200] Tokuji MIYASHITA. “Polymer LB Films.” In: Kobunshi 47.3 (1998), 122–125. issn: 2185-9825. doi: 10.1295/kobunshi.47.122. url: http://dx.doi.org/10.1295/kobunshi.47.122.

[201] Kiyoshi Oguchi et al. “LB Films of Poly(vinyl acetal)”. In: Polymer Journal 18.11 (1986), 887–890. issn: 1349-0540. doi: 10.1295/ polymj.18.887. url: http://dx.doi.org/10.1295/polymj.18. 887.

[202] Richard L. McCreery and Adam Johan Bergren. “Progress with Molecular Electronic Junctions: Meeting Experimental Challenges in Design and Fabrication”. In: Advanced Materials 21.43 (2009), 4303–4322. issn: 1521-4095. doi: 10.1002/adma.200802850. url: http://dx. doi.org/10.1002/adma.200802850.

[203] C. Joachim, J. K. Gimzewski, and A. Aviram. “Electronics using hybrid-molecular and mono-molecular devices”. In: Nature 408.6812 (2000), 541–548. issn: 1476-4687. doi: 10 . 1038 / 35046000. url: http://dx.doi.org/10.1038/35046000.

[204] Ludovico Valli. “Phthalocyanine-based Langmuir–Blodgett films as chemical sensors”. In: Advances in Colloid and Interface Science 116.1–3 (2005), 13–44. issn: 0001-8686. doi: 10.1016/j.cis.2005.04.008. url: http://dx.doi.org/10.1016/j.cis.2005.04.008.

[205] Sukhananazerin Abdulla and Biji Pullithadathil. “Unidirectional Langmuir–Blodgett- Mediated Alignment of Polyaniline-Functionalized Multiwalled Carbon Nanotubes for NH3 Gas Sensor Applications”. In: Langmuir 36.39 (2020), 11618–11628. issn: 1520-5827. doi: 10.1021/acs.langmuir. 0c02200. url: http : / / dx . doi . org / 10 . 1021 / acs . langmuir . 0c02200.

[206] Cheng Qian et al. “Facile preparation of self-assembled black phosphorusbased composite LB films as new chemical gas sensors”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 608 (2021), p. 125616. issn: 0927-7757. doi: 10.1016/j.colsurfa.2020.125616. url: http://dx.doi.org/10.1016/j.colsurfa.2020.125616.

[207] Ilya Gorbachev et al. “Langmuir-Blodgett Films of Arachidic and Stearic Acids as Sensitive Coatings for Chloroform HF SAW Sensors”. In: Sensors 23.1 (2022), p. 100. issn: 1424-8220. doi: 10.3390/ s23010100. url: http://dx.doi.org/10.3390/s23010100.

[208] Jos´e R. Siqueira et al. “Immobilization of biomolecules on nanostructured films for biosensing”. In: Biosensors and Bioelectronics 25.6 (2010), 1254–1263. issn: 0956-5663. doi: 10.1016/j.bios.2009.09. 043. url: http://dx.doi.org/10.1016/j.bios.2009.09.043.

[209] Hirohiko Tsuzuki et al. “A Novel Glucose Sensor with a Glucose Oxidase Monolayer Immobilized by the Langmuir–Blodgett Technique”. In: Chemistry Letters 17.8 (1988), 1265–1268. issn: 1348-0715. doi: 10.1246/cl.1988.1265. url: http://dx.doi.org/10.1246/cl. 1988.1265.

[210] Ilya Gorbachev et al. “Langmuir–Blodgett Films with Immobilized Glucose Oxidase Enzyme Molecules for Acoustic Glucose Sensor Application”. In: Sensors 23.11 (2023), p. 5290. issn: 1424-8220. doi: 10. 3390/s23115290. url: http://dx.doi.org/10.3390/s23115290.

[211] Ke-Hsuan Wang et al. “Architecture effects of glucose oxidase/Au nanoparticle composite Langmuir-Blodgett films on glucose sensing performance”. In: Applied Surface Science 366 (2016), 202–209. issn: 0169-4332. doi: 10 . 1016 / j . apsusc . 2016 . 01 . 047. url: http : //dx.doi.org/10.1016/j.apsusc.2016.01.047.

[212] L. A. Feigin et al. “Langmuir-Blodgett films of immunoglobulins — perspective material for biosensors”. In: Trends in Colloid and Interface Science VII. Steinkopff, 276–276. isbn: 9783798516762. doi: 10. 1007/bfb0118552. url: http://dx.doi.org/10.1007/bfb0118552.

[213] V. V. Erokhin et al. “Langmuir-blodgett films of immunoglobulins as sensing elements”. In: Il Nuovo Cimento D 12.9 (1990), 1253–1258. issn: 0392-6737. doi: 10.1007/bf02450391. url: http://dx.doi. org/10.1007/bf02450391.

[214] I.V. Turko, I.S. Yurkevich, and V.L. Chashchin. “Langmuir-Blodgett films of immunoglobulin G for immunosensors”. In: Thin Solid Films 205.1 (1991), 113–116. issn: 0040-6090. doi: 10.1016/0040-6090(91) 90481- c. url: http://dx.doi.org/10.1016/0040- 6090(91) 90481-c.

[215] A.P Girard-Egrot et al. “IgG1-glycolipidic LB films obtained by vertical deposition of an interfacial film formed through proteo-liposome spreading at the air/water interface”. In: Colloids and Surfaces B: Biointerfaces 23.4 (2002), 319–325. issn: 0927-7765. doi: 10.1016/ s0927- 7765(01)00263- 6. url: http://dx.doi.org/10.1016/ s0927-7765(01)00263-6.

[216] Shipra Solanki et al. “Langmuir–Blodgett Nanoassemblies of the MoS2–Au Composite at the Air–Water Interface for Dengue Detection”. In: ACS Applied Materials amp; Interfaces 10.3 (2018), 3020–3028. issn: 1944- 8252. doi: 10.1021/acsami.7b14391. url: http://dx.doi.org/ 10.1021/acsami.7b14391.

[217] Joanna Cabaj, Jadwiga So loducho, and Anna Nowakowska-Oleksy. “Langmuir–Blodgett film based biosensor for estimation of phenol derivatives”. In: Sensors and Actuators B: Chemical 143.2 (2010), 508–515. issn: 0925-4005. doi: 10.1016/j.snb.2009.09.047. url: http://dx.doi.org/10.1016/j.snb.2009.09.047.

[218] Fatma G¨ur et al. “Preparation of bio-electrodes via Langmuir-Blodgett technique for pharmaceutical and waste industries and their biosensor application”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 583 (2019), p. 124005. issn: 0927-7757. doi: 10. 1016/j.colsurfa.2019.124005. url: http://dx.doi.org/10. 1016/j.colsurfa.2019.124005.

[219] C.W. Pitt and L.M. Walpita. “Optical waveguiding in Langmuir films”. In: Electronics Letters 12.18 (1976), 479–481. issn: 1350-911X. doi: 10.1049/el:19760363. url: http://dx.doi.org/10.1049/el: 19760363.

[220] F. Grunfeld and C.W. Pitt. “Diacetylene Langmuir-Blodgett layers for integrated optics”. In: Thin Solid Films 99.1–3 (1983), 249–255. issn: 0040-6090. doi: 10.1016/0040-6090(83)90388-7. url: http: //dx.doi.org/10.1016/0040-6090(83)90388-7.

[221] Werner Hickel et al. “Optical waveguides from novel polymeric Langmuir- Blodgett multilayer assemblies”. In: Langmuir 6.8 (1990), 1403–1407. issn: 1520-5827. doi: 10.1021/la00098a014. url: http://dx.doi. org/10.1021/la00098a014.

[222] Sandeep Cherumukkil et al. “-Extended Bodipy Self-Assembly as Supramolecular Photonic Security Ink and Optical Waveguide”. In: Advanced Functional Materials 32.6 (2021). issn: 1616-3028. doi: 10.1002/ adfm . 202109041. url: http : / / dx . doi . org / 10 . 1002 / adfm . 202109041.

[223] I.R. Girling et al. “Observation of second-harmonic generation form Langmuir-Blodgett multilayers of a hemicyanine dye”. In: Thin Solid Films 132.1–4 (1985), 101–112. issn: 0040-6090. doi: 10.1016/0040- 6090(85)90462- 6. url: http://dx.doi.org/10.1016/0040- 6090(85)90462-6.

[224] I.R. Girling et al. “Observation of second-harmonic generation form Langmuir-Blodgett multilayers of a hemicyanine dye”. In: Thin Solid Films 132.1–4 (1985), 101–112. issn: 0040-6090. doi: 10.1016/0040- 6090(85)90462- 6. url: http://dx.doi.org/10.1016/0040- 6090(85)90462-6.

[225] C. S. Willand and D. J. Williams. “Nonlinear optical properties of polymeric materials”. In: Berichte der Bunsengesellschaft f¨ur physikalische Chemie 91.11 (1987), 1304–1310. issn: 0005-9021. doi: 10.1002/ bbpc.19870911145. url: http://dx.doi.org/10.1002/bbpc. 19870911145.

[226] Christoph Bubeck, Dieter Neher, and Anke Kaltbeitzel. “Nonlinear optical properties of thin organic films”. In: Makromolekulare Chemie. Macromolecular Symposia 37.1 (1990), 239–245. issn: 0258-0322. doi:

10.1002/masy.19900370120. url: http://dx.doi.org/10.1002/ masy.19900370120.

[227] P.-A. Chollet, F. Kajzar, and J. Messier. “Electric Field Induced Optical Second Harmonic Generation and Polarization Effects in Polydiacetylene Films”. In: Polydiacetylenes. Springer Netherlands, 1985, 317–324. isbn: 9789401727136. doi: 10.1007/978-94-017-2713- 6_23. url: http://dx.doi.org/10.1007/978-94-017-2713-6_23.

[228] M. Talukder et al. “Preparation of High Quality Thin Films. SHG Properties of Y-Type LB Films Prepared by Using Moving-Wall Type LB Deposition System”. In: Organic Thin Films for Photonic Applications. OTFA. Optica Publishing Group, 1995, p. MD.40. doi: 10.1364/otfa.1995.md.40. url: http://dx.doi.org/10.1364/ otfa.1995.md.40.

[229] T Sauer et al. “Development of novel chemical sensor devices based on LB films from phthalocyaninato-polysiloxane polymers”. In: Journal of Physics D: Applied Physics 23.1 (1990), 79–84. issn: 1361-6463. doi: 10.1088/0022-3727/23/1/013. url: http://dx.doi.org/10. 1088/0022-3727/23/1/013.

[230] Kiyoshi Yase et al. “Molecular orientations of substituted phthalocyaninatopolysiloxanes in Langmuir-Blodgett films”. In: Thin Solid Films 210–211 (1992), 22–25. issn: 0040-6090. doi: 10.1016/0040-6090(92)90157- 7. url: http://dx.doi.org/10.1016/0040-6090(92)90157-7.

[231] S. Palacin and A. Barraud. “Highly ordered Langmuir–Blodgett films based on semi-amphiphilic phthalocyanines”. In: J. Chem. Soc., Chem. Commun. 1 (1989), 45–47. issn: 0022-4936. doi: 10.1039/c39890000045. url: http://dx.doi.org/10.1039/c39890000045.

[232] David O. Oluwole et al. “First Example of Nonlinear Optical Materials Based on Nanoconjugates of Sandwich Phthalocyanines with Quantum Dots”. In: Chemistry – A European Journal 23.12 (2017), 2820–2830. issn: 1521-3765. doi: 10.1002/chem.201604401. url: http://dx.doi.org/10.1002/chem.201604401.

[233] Nadine Witkowski et al. “Grafting, self-organization and reactivity of double-decker rare-earth phthalocyanine”. In: Journal of Porphyrins and Phthalocyanines 23.11n12 (2019), 1523–1534. issn: 1099-1409. doi: 10.1142/s1088424619501736. url: http://dx.doi.org/ 10.1142/s1088424619501736.

[234] Gerald Brezesinski and Helmuth M¨ohwald. “Langmuir monolayers to study interactions at model membrane surfaces”. In: Advances in Colloid and Interface Science 100–102 (2003), 563–584. issn: 0001-8686. doi: 10.1016/s0001-8686(02)00071-4. url: http://dx.doi.org/ 10.1016/s0001-8686(02)00071-4.

[235] Gerald Brezesinski and Helmuth M¨ohwald. “Langmuir monolayers to study interactions at model membrane surfaces”. In: Advances in Colloid and Interface Science 100–102 (2003), 563–584. issn: 0001-8686. doi: 10.1016/s0001-8686(02)00071-4. url: http://dx.doi.org/ 10.1016/s0001-8686(02)00071-4.

[236] Andreas Santamaria et al. “Investigation on the relationship between lipid composition and structure in model membranes composed of extracted natural phospholipids”. In: (2022). doi: 10.26434/chemrxiv- 2022-mrfmx. url: http://dx.doi.org/10.26434/chemrxiv-2022mrfmx.

[237] Xueying Guo and Wuge H. Briscoe. “Molecular interactions, elastic properties, and nanostructure of Langmuir bacterial-lipid monolayers: Towards solving the mystery in bacterial membrane asymmetry”. In: Current Opinion in Colloid amp; Interface Science 67 (2023), p. 101731. issn: 1359-0294. doi: 10.1016/j.cocis.2023.101731. url: http://dx.doi.org/10.1016/j.cocis.2023.101731.

[238] Arun Radhakrishnan and Harden McConnell. “Condensed complexes in vesicles containing cholesterol and phospholipids”. In: Proceedings of the National Academy of Sciences 102.36 (2005), 12662–12666. issn: 1091-6490. doi: 10.1073/pnas.0506043102. url: http:// dx.doi.org/10.1073/pnas.0506043102.

[239] E. B. Watkins et al. “Membrane texture induced by specific protein binding and receptor clustering: active roles for lipids in cellular function”. In: Proceedings of the National Academy of Sciences 108.17 (2011), 6975–6980. issn: 1091-6490. doi: 10.1073/pnas.1014579108. url: http://dx.doi.org/10.1073/pnas.1014579108.

[240] Andr´e C. Machado and Luciano Caseli. “Interaction of nitrofurantoin with lipid langmuir monolayers as cellular membrane models distinguished with tensiometry and infrared spectroscopy”. In: Colloids and Surfaces B: Biointerfaces 188 (2020), p. 110794. issn: 0927-7765. doi:

10.1016/j.colsurfb.2020.110794. url: http://dx.doi.org/10. 1016/j.colsurfb.2020.110794.

[241] Richard A. Dluhy et al. “Design and Interfacing of an Automated Langmuir-Type Film Balance to an FT-IR Spectrometer”. In: Applied Spectroscopy 42.7 (1988), 1289–1293. issn: 1943-3530. doi: 10. 1366/0003702884430047. url: http://dx.doi.org/10.1366/ 0003702884430047.

[242] Margaret H. Vaughan et al. “Fourier transform infrared spectroscopic studies on model biological membranes deposited by the Langmuir- Blodgett technique”. In: Thin Solid Films 210–211 (1992), 574–576. issn: 0040-6090. doi: 10.1016/0040-6090(92)90345-c. url: http: //dx.doi.org/10.1016/0040-6090(92)90345-c.

[243] Jo˜ao Borges et al. “Recent Developments in Layer-by-Layer Assembly for Drug Delivery and Tissue Engineering Applications”. In: Advanced Healthcare Materials 13.8 (2024). issn: 2192-2659. doi: 10. 1002/adhm.202302713. url: http://dx.doi.org/10.1002/adhm. 202302713.

[244] Hyunah Ahn et al. “Hierarchical Topography with Tunable Micro- and Nanoarchitectonics for Highly Enhanced Cardiomyocyte Maturation via Multi-Scale Mechanotransduction”. In: Advanced Healthcare Materials 12.12 (2023). issn: 2192-2659. doi: 10.1002/adhm.202202371. url: http://dx.doi.org/10.1002/adhm.202202371.

[245] Katsuhiko Ariga et al. “Materials Nanoarchitectonics as Cell Regulators”. In: ChemNanoMat 5.6 (2019), 692–702. issn: 2199-692X. doi: 10.1002/cnma.201900207. url: http://dx.doi.org/10.1002/ cnma.201900207.

[246] Jingwen Song, Xiaofang Jia, and Katsuhiko Ariga. “Methods with Nanoarchitectonics for Small Molecules and Nanostructures to Regulate Living Cells”. In: Small Methods 4.10 (2020). issn: 2366-9608. doi: 10.1002/smtd.202000500. url: http://dx.doi.org/10. 1002/smtd.202000500.

[247] Venkata Krishnan et al. “Vortex-Aligned Fullerene Nanowhiskers as a Scaffold for Orienting Cell Growth”. In: ACS Applied Materials amp; Interfaces 7.28 (2015), 15667–15673. issn: 1944-8252. doi: 10.1021/ acsami.5b04811. url: http://dx.doi.org/10.1021/acsami. 5b04811.

[248] Kosuke Minami et al. “Highly Ordered 1D Fullerene Crystals for Concurrent Control of Macroscopic Cellular Orientation and Differentiation toward Large-Scale Tissue Engineering”. In: Advanced Materials 27.27 (2015), 4020–4026. issn: 1521-4095. doi: 10.1002/adma. 201501690. url: http://dx.doi.org/10.1002/adma.201501690.

[249] Jingwen Song et al. “Large-Area Aligned Fullerene Nanocrystal Scaffolds as Culture Substrates for Enhancing Mesenchymal Stem Cell Self-Renewal and Multipotency”. In: ACS Applied Nano Materials 3.7 (2020), 6497–6506. issn: 2574-0970. doi: 10.1021/acsanm.0c00973. url: http://dx.doi.org/10.1021/acsanm.0c00973.

[250] Wenyan Lyu et al. “Manipulating the Dynamic Adaptivity of a Fluid Interface to Maintain the Multipotency of Mesenchymal Stromal Cells”. In: Advanced Healthcare Materials 12.24 (2023). issn: 2192-2659. doi: 10.1002/adhm.202300666. url: http://dx.doi.org/10.1002/ adhm.202300666.

[251] Xiaofang Jia et al. “Adaptive liquid interfaces induce neuronal differentiation of mesenchymal stem cells through lipid raft assembly”. In: Nature Communications 13.1 (2022). issn: 2041-1723. doi: 10.1038/ s41467-022-30622-y. url: http://dx.doi.org/10.1038/s41467- 022-30622-y.

[252] Xiaofang Jia et al. “Modulation of Mesenchymal Stem Cells Mechanosensing at Fluid Interfaces by Tailored Self-Assembled Protein Monolayers”. In: Small 15.5 (2019). issn: 1613-6829. doi: 10.1002/smll. 201804640. url: http://dx.doi.org/10.1002/smll.201804640.

[253] Xiaofang Jia et al. “Adaptive Liquid Interfacially Assembled Protein Nanosheets for Guiding Mesenchymal Stem Cell Fate”. In: Advanced Materials 32.4 (2019). issn: 1521-4095. doi: 10.1002/adma. 201905942. url: http://dx.doi.org/10.1002/adma.201905942.

[254] Jingwen Song et al. “Bio-gel nanoarchitectonics in tissue engineering”. In: Nanoscale 16.28 (2024), 13230–13246. issn: 2040-3372. doi: 10. 1039/d4nr00609g. url: http://dx.doi.org/10.1039/d4nr00609g.

[255] Rikako Hama et al. “Recent Developments in Biopolymer-Based Hydrogels for Tissue Engineering Applications”. In: Biomolecules 13.2 (2023), p. 280. issn: 2218-273X. doi: 10.3390/biom13020280. url: http://dx.doi.org/10.3390/biom13020280.

[256] T. Dubrovsky, S. Vakula, and C. Nicolini. “Preparation and immobilization of Langmuir-Blodgett films of antibodies conjugated to enzymes for potentiometric sensor application”. In: Sensors and Actuators B: Chemical 22.1 (1994), 69–73. issn: 0925-4005. doi: 10.1016/ 0925-4005(94)01258-x. url: http://dx.doi.org/10.1016/0925- 4005(94)01258-x.

[257] M. Sriyudthsak, H. Yamagishi, and T. Moriizumi. “Enzyme-immobilized Langmuir-Blodgett film for a biosensor”. In: Thin Solid Films 160.1–2 (1988), 463–469. issn: 0040-6090. doi: 10 . 1016 / 0040 - 6090(88 ) 90092- 2. url: http://dx.doi.org/10.1016/0040- 6090(88) 90092-2.

[258] Agn`es P. Girard-Egrot, St´ephanie Godoy, and Lo¨ıc J. Blum. “Enzyme association with lipidic Langmuir–Blodgett films: Interests and applications in nanobioscience”. In: Advances in Colloid and Interface Science 116.1–3 (2005), 205–225. issn: 0001-8686. doi: 10.1016/j. cis.2005.04.006. url: http://dx.doi.org/10.1016/j.cis. 2005.04.006.

[259] St´ephanie Godoy et al. “Kinetics Study of Bungarus fasciatus Venom Acetylcholinesterase Immobilised on a Langmuir–Blodgett Proteo-Glycolipidic Bilayer”. In: ChemBioChem 6.2 (2005), 395–404. issn: 1439-7633. doi: 10.1002/cbic.200400277. url: http://dx.doi.org/10. 1002/cbic.200400277.

[260] Camila Gouveia Barbosa et al. “Copolymers and enzymes blended as LB films changing the bioelectronics properties of interfaces”. In: Colloid and Interface Science Communications 27 (2018), 40–44. issn: 2215-0382. doi: 10 . 1016 / j . colcom . 2018 . 10 . 001. url: http : //dx.doi.org/10.1016/j.colcom.2018.10.001.

[261] Felipe Tejada Araujo, Laura Oliveira Peres, and Luciano Caseli. “Conjugated Polymers Blended with Lipids and Galactosidase as Langmuir–Blodgett Films To Control the Biosensing Properties of Nanostructured Surfaces”. In: Langmuir 35.22 (2019), 7294–7303. issn: 1520- 5827. doi: 10.1021/acs.langmuir.9b00536. url: http://dx.doi. org/10.1021/acs.langmuir.9b00536.

[262] Katsuhiko Ariga. “Interfaces Working for Biology: Solving Biological Mysteries and Opening Up Future Nanoarchitectonics”. In: Chem-

NanoMat 2.5 (2016), 333–343. issn: 2199-692X. doi: 10.1002/cnma. 201600053. url: http://dx.doi.org/10.1002/cnma.201600053.

[263] Anna M. Bibo and Ian R. Peterson. “Phase diagrams of monolayers of the long chain fatty acids”. In: Advanced Materials 2.6–7 (1990), 309–311. issn: 1521-4095. doi: 10.1002/adma.19900020608. url: http://dx.doi.org/10.1002/adma.19900020608.

[264] Katsuhiko Ariga. “Langmuir–Blodgett Nanoarchitectonics, Out of the Box”. In: Accounts of Materials Research 3.4 (2021), 404–410. issn: 2643-6728. doi: 10.1021/accountsmr.1c00240. url: http://dx. doi.org/10.1021/accountsmr.1c00240.

[265] Syed Arshad Hussain et al. “Unique supramolecular assembly through Langmuir – Blodgett (LB) technique”. In: Heliyon 4.12 (2018), e01038. issn: 2405-8440. doi: 10.1016/j.heliyon.2018.e01038. url: http: //dx.doi.org/10.1016/j.heliyon.2018.e01038.

[266] V. I. Troitsky et al. “Instrument for depositing Langmuir–Blodgett films composed of alternating monolayers using a protective layer of water”. In: Review of Scientific Instruments 67.12 (1996), 4216–4223. issn: 1089-7623. doi: 10.1063/1.1147571. url: http://dx.doi. org/10.1063/1.1147571.

[267] Luzhu Xu et al. “Continuous Langmuir–Blodgett Deposition and Transfer by Controlled Edge-to-Edge Assembly of Floating 2D Materials”. In: Langmuir 35.1 (2018), 51–59. issn: 1520-5827. doi: 10.1021/ acs.langmuir.8b03173. url: http://dx.doi.org/10.1021/acs. langmuir.8b03173.

[268] Hyun-Kyung Kim et al. “In Situ synthesis of Three-Dimensional Self- Assembled SnO2 - Reduced Graphene Oxide Architecture for Lithium Ion Batteries”. In: ECS Meeting Abstracts MA2015-01.2 (2015), 573–573. issn: 2151-2043. doi: 10.1149/ma2015-01/2/573. url: http://dx. doi.org/10.1149/ma2015-01/2/573.

[269] Sriramprabha Ramasamy, Ponpandian Nagamony, and Viswanathan Chinnuswamy. “Self-assembled SnO2/reduced graphene oxide nanocomposites via Langmuir-Blodgett technique as anode materials for Li-ion batteries”. In: Materials Letters 218 (2018), 295–298. issn: 0167-577X. doi: 10.1016/j.matlet.2018.01.177. url: http://dx.doi.org/ 10.1016/j.matlet.2018.01.177.

[270] Mohamed B. Zakaria et al. “Self-Construction from 2D to 3D: One-Pot Layer-by-Layer Assembly of Graphene Oxide Sheets Held Together by Coordination Polymers”. In: Angewandte Chemie 128.29 (2016), 8566–8570. issn: 1521-3757. doi: 10.1002/ange.201603223. url: http://dx.doi.org/10.1002/ange.201603223.

[271] Yan Nie et al. “Controlled fabrication of biocompatible graphene oxide Langmuir–Blodgett films by size and surface property manipulation”. In: Journal of Dispersion Science and Technology 43.12 (2021), 1747–1754. issn: 1532-2351. doi: 10.1080/01932691.2021.1880430. url: http://dx.doi.org/10.1080/01932691.2021.1880430.

[272] Katharine L. Harrison, Laura B. Biedermann, and Kevin R. Zavadil. “Mechanical Properties of Water-Assembled Graphene Oxide Langmuir Monolayers: Guiding Controlled Transfer”. In: Langmuir 31.36 (2015), 9825–9832. issn: 1520-5827. doi: 10.1021/acs.langmuir. 5b01994. url: http : / / dx . doi . org / 10 . 1021 / acs . langmuir . 5b01994.

[273] Jongdeok Park et al. “Phase transitions and morphology control of Langmuir-Blodgett (LB) films of graphene oxide”. In: Journal of Colloid and Interface Science 684 (2025), 215–224. issn: 0021-9797. doi: 10.1016/j.jcis.2025.01.044. url: http://dx.doi.org/10. 1016/j.jcis.2025.01.044.

[274] Gurpreet Kaur Bhullar, Ramneek Kaur, and K.K. Raina. “Growth, Morphology, and Electrical Characterization of Polyaniline–ZnO Nanocomposite Langmuir–Blodgett Thin Films”. In: Journal of Electronic Materials 44.10 (2015), 3422–3429. issn: 1543-186X. doi: 10.1007/ s11664-015-3868-4. url: http://dx.doi.org/10.1007/s11664- 015-3868-4.

[275] Xiaolin Li et al. “Langmuir`a´ıBlodgett Assembly of Densely Aligned Single-Walled Carbon Nanotubes from Bulk Materials”. In: Journal of the American Chemical Society 129.16 (2007), 4890¨A`ı4891. issn: 1520-5126. doi: 10.1021/ja071114e. url: http://dx.doi.org/10. 1021/ja071114e.

[276] Xiaolin Li et al. “Langmuir`a´ıBlodgett Assembly of Densely Aligned Single-Walled Carbon Nanotubes from Bulk Materials”. In: Journal of the American Chemical Society 129.16 (2007), 4890¨A`ı4891. issn:

1520-5126. doi: 10.1021/ja071114e. url: http://dx.doi.org/10. 1021/ja071114e.

[277] Michal Swierczewski and Thomas B¨urgi. “Langmuir and Langmuir–Blodgett Films of Gold and Silver Nanoparticles”. In: Langmuir 39.6 (2023), 2135–2151. issn: 1520-5827. doi: 10.1021/acs.langmuir.2c02715. url: http://dx.doi.org/10.1021/acs.langmuir.2c02715.

[278] S. Paul et al. “Langmuir-Blodgett Film Deposition of Metallic Nanoparticles and Their Application to Electronic Memory Structures”. In: Nano Letters 3.4 (2003), 533–536. issn: 1530-6992. doi: 10.1021/ nl034008t. url: http://dx.doi.org/10.1021/nl034008t.

[279] Qijie Guo et al. “Patterned Langmuir-Blodgett Films of Monodisperse Nanoparticles of Iron Oxide Using Soft Lithography”. In: Journal of the American Chemical Society 125.3 (2002), 630–631. issn: 1520- 5126. doi: 10.1021/ja0275764. url: http://dx.doi.org/10. 1021/ja0275764.

[280] Konrad Cyprych et al. “Plasmonic Nanoparticles Driven Enhanced Light Amplification in a Local 2D and 3D Self-Assembly”. In: Nanomaterials 8.12 (2018), p. 1051. issn: 2079-4991. doi: 10.3390/nano8121051. url: http://dx.doi.org/10.3390/nano8121051.

[281] Joydeep Chowdhury, Somsubhra Saha, and Manash Ghosh. “Selfassembly of metal nanocolloids entrapped in Langmuir Blodgett Film templates: Evidence of efficient SERS sensing platforms”. In: Materials Today: Proceedings 5.3 (2018), 10071–10076. issn: 2214-7853. doi: 10.1016/j.matpr.2017.11.001. url: http://dx.doi.org/10. 1016/j.matpr.2017.11.001.

[282] Chia-Chen Lin et al. “Langmuir-Blodgett Films of Alkanethiolate Gold Nanorods”. In: Journal of the Chinese Chemical Society 50.5 (2003), 1015–1021. issn: 2192-6549. doi: 10.1002/jccs.200300143. url: http://dx.doi.org/10.1002/jccs.200300143.

[283] Ran Wang et al. “Self-Assembled Black Phosphorus-Based Composite Langmuir–Blodgett Films with an Enhanced Photocurrent Generation Capability and Surface-Enhanced Raman Scattering Properties”. In: ACS Omega 6.6 (2021), 4430–4439. issn: 2470-1343. doi: 10.1021/acsomega.0c05832. url: http://dx.doi.org/10.1021/ acsomega.0c05832.

[284] Na Li et al. “Chemical gas sensor, surface enhanced Raman scattering and photoelectrics of composite Langmuir-Blodgett films consisting of polypeptide and dye molecules”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 663 (2023), p. 131067. issn: 0927-7757. doi: 10.1016/j.colsurfa.2023.131067. url: http://dx.doi.org/10.1016/j.colsurfa.2023.131067.

[285] Rie Makiura. “Creation of metal–organic framework nanosheets by the Langmuir-Blodgett technique”. In: Coordination Chemistry Reviews 469 (2022), p. 214650. issn: 0010-8545. doi: 10.1016/j.ccr.2022. 214650. url: http://dx.doi.org/10.1016/j.ccr.2022.214650.

[286] Bin Bai, Dong Wang, and Li-Jun Wan. “Synthesis of Covalent Organic Framework Films at Interfaces”. In: Bulletin of the Chemical Society of Japan 94.3 (2021), 1090–1098. issn: 1348-0634. doi: 10. 1246/bcsj.20200391. url: http://dx.doi.org/10.1246/bcsj. 20200391.

[287] Soraya Sangiao et al. “All-Carbon Electrode Molecular Electronic Devices Based on Langmuir–Blodgett Monolayers”. In: Small 13.7 (2016). issn: 1613-6829. doi: 10.1002/smll.201603207. url: http: //dx.doi.org/10.1002/smll.201603207.

[288] Camilla Baratto et al. “On the alignment of ZnO nanowires by Langmuir – Blodgett technique for sensing application”. In: Applied Surface Science 528 (2020), p. 146959. issn: 0169-4332. doi: 10.1016/ j.apsusc.2020.146959. url: http://dx.doi.org/10.1016/j. apsusc.2020.146959.

[289] G. Decher, J.D. Hong, and J. Schmitt. “Buildup of ultrathin multilayer films by a self-assembly process: III. Consecutively alternating adsorption of anionic and cationic polyelectrolytes on charged surfaces”. In: Thin Solid Films 210–211 (1992), 831–835. issn: 0040-6090. doi: 10.1016/0040-6090(92)90417-a. url: http://dx.doi.org/ 10.1016/0040-6090(92)90417-a.

[290] Wieslaw I. Gruszecki, Mariusz Gagos, and Peter Kernen. “Polyene antibiotic amphotericin B in monomolecular layers: spectrophotometric and scanning force microscopic analysis”. In: FEBS Letters 524.1–3 (2002), 92–96. issn: 1873-3468. doi: 10 . 1016 / s0014 - 5793(02 ) 03009- 0. url: http://dx.doi.org/10.1016/s0014- 5793(02) 03009-0.

[291] Masato Ito et al. “Hyper 100 °C Langmuir–Blodgett (Langmuir–Schaefer) Technique for Organized Ultrathin Film of Polymeric Semiconductors”. In: Langmuir 38.17 (2021), 5237–5247. issn: 1520-5827. doi: 10.1021/acs.langmuir.1c02596. url: http://dx.doi.org/10. 1021/acs.langmuir.1c02596.

[292] Masato Ito et al. “100 °C-Langmuir–Blodgett Method for Fabricating Highly Oriented, Ultrathin Films of Polymeric Semiconductors”. In: ACS Applied Materials amp; Interfaces 12.50 (2020), 56522–56529. issn: 1944-8252. doi: 10.1021/acsami.0c18349. url: http://dx. doi.org/10.1021/acsami.0c18349.

[293] Takatoshi Maeda et al. “Vortex Flow-controlled Circularly Polarized Luminescence of Achiral Pt(II) Complex Aggregates Assembled at the Air-Water Interface”. In: Small Methods 6.12 (2022). issn: 2366-9608. doi: 10.1002/smtd.202200936. url: http://dx.doi.org/10.1002/ smtd.202200936.

[294] Taizo Mori et al. “Carbon Nanosheets by Morphology-Retained Carbonization of Two-Dimensional Assembled Anisotropic Carbon Nanorings”. In: Angewandte Chemie International Edition 57.31 (2018), 9679–9683. issn: 1521-3773. doi: 10.1002/anie.201803859. url: http://dx.doi.org/10.1002/anie.201803859.

[295] Mutsuo Matsumoto et al. “A trough with radial compression for studies of monolayers and fabrication of Langmuir-Blodgett films”. In: Thin Solid Films 280.1–2 (1996), 238–243. issn: 0040-6090. doi: 10.1016/0040-6090(95)08243-3. url: http://dx.doi.org/10. 1016/0040-6090(95)08243-3.

[296] Andr´e Barraud and Michel Vandevyver. “A trough for continuous fabrication of Langmuir-Blodgett films”. In: Thin Solid Films 99.1–3 (1983), 221–225. issn: 0040-6090. doi: 10 . 1016 / 0040 - 6090(83 ) 90384- x. url: http://dx.doi.org/10.1016/0040- 6090(83) 90384-x.

[297] Katsuhiko Ariga, Jonathan P. Hill, and Qingmin Ji. “Layer-by-layer assembly as a versatile bottom-up nanofabrication technique for exploratory research and realistic application”. In: Physical Chemistry Chemical Physics 9.19 (2007), p. 2319. issn: 1463-9084. doi: 10 . 1039/b700410a. url: http://dx.doi.org/10.1039/b700410a.

[298] Ming Zhou et al. “Controlled Synthesis of Large-Area and Patterned Electrochemically Reduced Graphene Oxide Films”. In: Chemistry – A European Journal 15.25 (2009), 6116–6120. issn: 1521-3765. doi: 10.1002/chem.200900596. url: http://dx.doi.org/10.1002/ chem.200900596.

[299] Elena Gorenskaia et al. “Fabrication of metallic and non-metallic top electrodes for large-area molecular junctions”. In: Nanoscale 13.20 (2021), 9055–9074. issn: 2040-3372. doi: 10.1039/d1nr00917f. url: http://dx.doi.org/10.1039/d1nr00917f.

[300] Markus Retsch et al. “Fabrication of Large-Area, Transferable Colloidal Monolayers Utilizing Self-Assembly at the Air/Water Interface”. In: Macromolecular Chemistry and Physics 210.3–4 (2009), 230–241. issn: 1521-3935. doi: 10.1002/macp.200800484. url: http://dx. doi.org/10.1002/macp.200800484.

[301] Hyeri Kim et al. “Spontaneous hybrids of graphene and carbon nanotube arrays at the liquid–gas interface for Li-ion battery anodes”. In: Chemical Communications 54.41 (2018), 5229–5232. issn: 1364- 548X. doi: 10.1039/c8cc02148a. url: http://dx.doi.org/10. 1039/c8cc02148a.

[302] Hee-Sung Jeong et al. “Oriented layered assemblies of graphene nanosheets/Fe3O4 nanoparticles as a superior anode material for lithium ion batteries”. In: Applied Surface Science 508 (2020), p. 144416. issn: 0169-4332. doi: 10.1016/j.apsusc.2019.144416. url: http://dx.doi.org/ 10.1016/j.apsusc.2019.144416.

[303] Hee-Sung Jeong et al. “Oriented wrinkle textures of free-standing graphene nanosheets: application as a high-performance lithium-ion battery anode”. In: Carbon Letters 31.2 (2020), 277–285. issn: 2233- 4998. doi: 10.1007/s42823-020-00163-9. url: http://dx.doi. org/10.1007/s42823-020-00163-9.

[304] Xin-Bing Cheng et al. “A Review of Solid Electrolyte Interphases on Lithium Metal Anode”. In: Advanced Science 3.3 (2015). issn: 2198- 3844. doi: 10.1002/advs.201500213. url: http://dx.doi.org/ 10.1002/advs.201500213.

[305] Qin Liu et al. “Langmuir–Blodgett Nanowire Devices for In Situ Probing of Zinc-Ion Batteries”. In: Small 15.30 (2019). issn: 1613-6829. doi: 10.1002/smll.201902141. url: http://dx.doi.org/10. 1002/smll.201902141.

[306] Mutsuyoshi Matsumoto, Hiroaki Tachibana, and Takayoshi Nakamura. “Applications of Organic Conductors: Molecular Electronics”. In: Organic Conductors. CRC Press, 2022, 759–790. isbn: 9780367811907. doi: 10.1201/9780367811907-16. url: http://dx.doi.org/10. 1201/9780367811907-16.

[307] P.S. Vincett and G.G. Roberts. “Electrical and photoelectrical transport properties of Langmuir-Blodgett films and a discussion of possible device applications”. In: Thin Solid Films 68.1 (1980), 135–171. issn: 0040-6090. doi: 10.1016/0040-6090(80)90143-1. url: http: //dx.doi.org/10.1016/0040-6090(80)90143-1.

[308] Martin R. Bryce and Michael C. Petty. “Electrically conductive Langmuir–Blodgett films of charge-transfer materials”. In: Nature 374.6525 (1995), 771–776. issn: 1476-4687. doi: 10 . 1038 / 374771a0. url: http://dx.doi.org/10.1038/374771a0.

[309] Robert M Metzger and Charles A Panetta. “Langmur-Blodgett films of potential organic rectifiers: New scanning tunneling microscopy and non-linear optics results”. In: Synthetic Metals 42.1–2 (1991), 1407–1413. issn: 0379-6779. doi: 10.1016/0379-6779(91)91868-b. url: http://dx.doi.org/10.1016/0379-6779(91)91868-b.

[310] Douglas H. Banning et al. “ChemFET Anion Sensor Based on MOF Nanoparticles”. In: ChemPlusChem 90.1 (2024). issn: 2192-6506. doi: 10.1002/cplu.202400622. url: http://dx.doi.org/10.1002/ cplu.202400622.

[311] Miguel A. Andr´es et al. “Methanol and Humidity Capacitive Sensors Based on Thin Films of MOF Nanoparticles”. In: ACS Applied Materials amp; Interfaces 12.3 (2020), 4155–4162. issn: 1944-8252. doi: 10.1021/acsami.9b20763. url: http://dx.doi.org/10.1021/ acsami.9b20763.

[312] Fabio A. Scholl et al. “Carbon Nanotubes Arranged As Smart Interfaces in Lipid Langmuir–Blodgett Films Enhancing the Enzymatic Properties of Penicillinase for Biosensing Applications”. In: ACS Applied Materials amp; Interfaces 9.36 (2017), 31054–31066. issn: 1944- 8252. doi: 10.1021/acsami.7b08095. url: http://dx.doi.org/ 10.1021/acsami.7b08095.

[313] Ritu Malik, Nirav Joshi, and Vijay K. Tomer. “Advances in the designs and mechanisms of MoO3 nanostructures for gas sensors: a holistic review”. In: Materials Advances 2.13 (2021), 4190–4227. issn: 2633-5409. doi: 10.1039/d1ma00374g. url: http://dx.doi.org/ 10.1039/d1ma00374g.

[314] Na Li et al. “Gas-Responsive and Self-Powered Visual Composite Langmuir–Blodgett Films for Ultrathin Gas Sensors”. In: Langmuir 38.21 (2022), 6761–6770. issn: 1520-5827. doi: 10.1021/acs.langmuir. 2c00835. url: http : / / dx . doi . org / 10 . 1021 / acs . langmuir . 2c00835.

[315] Tan Nhiem Ly and Sangkwon Park. “Highly sensitive gas sensor using hierarchically self-assembled thin films of graphene oxide and gold nanoparticles”. In: Journal of Industrial and Engineering Chemistry 67 (2018), 417–428. issn: 1226-086X. doi: 10.1016/j.jiec.2018. 07.016. url: http://dx.doi.org/10.1016/j.jiec.2018.07.016.

[316] Tong Zhang et al. “Fewer-layer conductive metal-organic Langmuir- Blodgett films as electrocatalysts enable an ultralow detection limit of H2O2”. In: Applied Surface Science 539 (2021), p. 148255. issn: 0169-4332. doi: 10.1016/j.apsusc.2020.148255. url: http://dx. doi.org/10.1016/j.apsusc.2020.148255.

[317] C.S. Winter et al. “Langmuir-Blodgett films from preformed polymers: derivatives of octadec-1-ene-maleic anhydride copolymers”. In: Thin Solid Films 134.1–3 (1985), 49–55. issn: 0040-6090. doi: 10.1016/ 0040-6090(85)90116-6. url: http://dx.doi.org/10.1016/0040- 6090(85)90116-6.

[318] Motoko Uchida et al. “Control of surface chemical structure and functional property of Langmuir-Blodgett film composed of new polymerizable amphiphile with a sodium sulfonate”. In: Macromolecules 24.11 (1991), 3238–3243. issn: 1520-5835. doi: 10.1021/ma00011a031. url: http://dx.doi.org/10.1021/ma00011a031.

[319] F´abio A. Scholl et al. “Exploring Langmuir-Blodgett films with phospholipidgraphene oxide/MnO2 as a hybrid nanostructured interface for supercapacitor applications”. In: Colloids and Surfaces A: Physicochemical and Engineering Aspects 664 (2023), p. 131128. issn: 0927-7757. doi: 10.1016/j.colsurfa.2023.131128. url: http://dx.doi.org/10. 1016/j.colsurfa.2023.131128.

[320] M. S. Kim et al. “Fabricating multifunctional nanoparticle membranes by a fast layer-by-layer Langmuir–Blodgett process: application in lithium–sulfur batteries”. In: Journal of Materials Chemistry A 4.38 (2016), 14709–14719. issn: 2050-7496. doi: 10.1039/c6ta06018h. url: http://dx.doi.org/10.1039/c6ta06018h.

[321] Tianshui Zheng et al. “Stability of Langmuir-Blodgett film/alumina, and Langmuir-Blodgett film/gold multilayer structures”. In: Thin Solid Films 197.1–2 (1991), 327–333. issn: 0040-6090. doi: 10.1016/0040- 6090(91)90243- q. url: http://dx.doi.org/10.1016/0040- 6090(91)90243-q.

[322] A.J. Pal et al. “Langmuir-Blodgett films of conjugated polymers: electroluminescence and charge transport mechanisms”. In: IEEE Journal of Selected Topics in Quantum Electronics 4.1 (1998), 137–143. issn: 1077-260X. doi: 10.1109/2944.669489. url: http://dx.doi.org/ 10.1109/2944.669489.

[323] Gero Decher. “Fuzzy Nanoassemblies: Toward Layered Polymeric Multicomposites”. In: Science 277.5330 (1997), 1232–1237. issn: 1095- 9203. doi: 10.1126/science.277.5330.1232. url: http://dx. doi.org/10.1126/science.277.5330.1232.

[324] F. W. Embs, H. H. Winter, and G. Wegner. “Langmuir-Blodgett multilayer assembly by a continuous process using a steadily flowing subphase”. In: Langmuir 9.7 (1993), 1618–1621. issn: 1520-5827. doi: 10.1021/la00031a003. url: http://dx.doi.org/10.1021/ la00031a003.

[325] P. H. B. Aoki et al. “Layer-by-Layer Technique as a New Approach to Produce Nanostructured Films Containing Phospholipids as Transducers in Sensing Applications”. In: Langmuir 25.4 (2009), 2331–2338. issn: 1520-5827. doi: 10.1021/la802696j. url: http://dx.doi. org/10.1021/la802696j.

[326] Katsuhiko Ariga. “Nanoarchitectonics Revolution and Evolution: From Small Science to Big Technology”. In: Small Science 1.1 (2020). issn: 2688-4046. doi: 10.1002/smsc.202000032. url: http://dx.doi. org/10.1002/smsc.202000032.

[327] Katsuhiko Ariga and Yusuke Yamauchi. “Nanoarchitectonics from Atom to Life”. In: Chemistry – An Asian Journal 15.6 (2020), 718–728. issn: 1861-471X. doi: 10.1002/asia.202000106. url: http://dx. doi.org/10.1002/asia.202000106.

[328] Katsuhiko Ariga and Rawil Fakhrullin. “Materials Nanoarchitectonics from Atom to Living Cell: A Method for Everything”. In: Bulletin of the Chemical Society of Japan 95.5 (2022), 774–795. issn: 1348-0634. doi: 10.1246/bcsj.20220071. url: http://dx.doi.org/10.1246/ bcsj.20220071.

[329] Katsuhiko Ariga. “Nanoarchitectonics: what’s coming next after nanotechnology?” In: Nanoscale Horizons 6.5 (2021), 364–378. issn: 2055- 6764. doi: 10.1039/d0nh00680g. url: http://dx.doi.org/10. 1039/d0nh00680g.

[330] Andrea R. Tao, Jiaxing Huang, and Peidong Yang. “Langmuir-Blodgettry of Nanocrystals and Nanowires”. In: Accounts of Chemical Research 41.12 (2008), pp. 1662–1673. issn: 0001-4842. doi: 10.1021/ ar8000525. url: https://doi.org/10.1021/ar8000525.

[331] Jingwen Song et al. “Lateral nanoarchitectonics from nano to life: ongoing challenges in interfacial chemical science”. In: Chemical Science 15.45 (2024), 18715–18750. issn: 2041-6539. doi: 10 . 1039 / d4sc05575f. url: http://dx.doi.org/10.1039/d4sc05575f.

[332] Michihiro Ohnishi et al. “Gassensitivity of Modified Surfaces of a Surface Acoustic Wave Device by Chemical Adsorption Technique and Langmuir-Blodgett Technique”. In: Japanese Journal of Applied Physics 33.10R (1994), p. 5981. issn: 1347-4065. doi: 10.1143/jjap. 33.5981. url: http://dx.doi.org/10.1143/jjap.33.5981.

"""

PROVIDERS = {
    "deepseek": {
        "name": "DeepSeek",
        "api_key": "DEEPSEEK_API_KEY",
        "model_key": "DEEPSEEK_MODEL",
        "default_model": "deepseek-v4-pro",
        "url": "https://api.deepseek.com/chat/completions",
    },
    "claude": {
        "name": "Claude",
        "api_key": "CLAUDE_API_KEY",
        "model_key": "CLAUDE_MODEL",
        "default_model": "claude-sonnet-5-6",
        "url": "https://api.anthropic.com/v1/messages",
        "anthropic": True,
    },
    "openai": {
        "name": "OpenAI",
        "api_key": "OPENAI_API_KEY",
        "model_key": "OPENAI_MODEL",
        "default_model": "gpt-6.1-terra",
        "url": "https://api.openai.com/v1/chat/completions",
    },
    "qwen": {
        "name": "Qwen",
        "api_key": "QWEN_API_KEY",
        "model_key": "QWEN_MODEL",
        "default_model": "qwen4-max",
        "url": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions",
    },
}


def read_string_constant(source_path: Path, constant_name: str) -> str:
    """Read a top-level string constant without executing the source script."""
    module = ast.parse(source_path.read_text(encoding="utf-8"), filename=str(source_path))

    for statement in module.body:
        if isinstance(statement, ast.Assign):
            targets = statement.targets
            value = statement.value
        elif isinstance(statement, ast.AnnAssign):
            targets = [statement.target]
            value = statement.value
        else:
            continue

        if any(
            isinstance(target, ast.Name) and target.id == constant_name
            for target in targets
        ):
            constant = ast.literal_eval(value)
            if not isinstance(constant, str):
                raise TypeError(
                    f"A constante {constant_name} em {source_path} não é uma string."
                )
            return constant

    raise ValueError(f"Constante {constant_name} não encontrada em {source_path}.")


def create_results_folder() -> Path:
    folder_name = datetime.now().strftime("result_%d%m%y_%H:%M")
    results_folder = OUTPUT_ROOT / folder_name
    results_folder.mkdir(parents=True, exist_ok=False)
    return results_folder


def load_environment_file() -> None:
    env_path = PROJECT_ROOT / ".env"
    if not env_path.is_file():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        name, separator, value = line.partition("=")
        if not separator:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(name.strip(), value)


def review_with_model(
    provider_id: str,
    provider: dict[str, object],
    system_prompt: str,
    article_and_rubric: str,
) -> tuple[str, str]:
    api_key_name = str(provider["api_key"])
    api_key = os.environ.get(api_key_name)
    if not api_key:
        raise RuntimeError(
            f"Defina a variável de ambiente {api_key_name} para usar {provider['name']}."
        )

    model = os.environ.get(
        str(provider["model_key"]), str(provider["default_model"])
    )
    is_anthropic = bool(provider.get("anthropic"))
    headers = {"Content-Type": "application/json"}
    if is_anthropic:
        headers["x-api-key"] = api_key
        headers["anthropic-version"] = "2023-06-01"
        request_body = {
            "model": model,
            "max_tokens": 8192,
            "system": system_prompt,
            "messages": [{"role": "user", "content": article_and_rubric}],
        }
    else:
        headers["Authorization"] = f"Bearer {api_key}"
        request_body = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": article_and_rubric},
            ],
        }

    request = Request(
        str(provider["url"]),
        data=json.dumps(request_body).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urlopen(request, timeout=600) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if is_anthropic:
        content = "\n".join(
            block.get("text", "")
            for block in payload.get("content", [])
            if block.get("type") == "text"
        )
    else:
        content = payload["choices"][0]["message"]["content"]
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError(f"A API do {provider['name']} retornou uma resposta vazia.")

    return content.strip(), model


def gerar_resultados(output_dir: Path | None = None) -> Path:
    load_environment_file()
    system_prompt = SYSTEM_PROMPT
    article_and_rubric = f"{EVALUATION_PROMPT}{ARTIGO}"
    if output_dir is None:
        results_folder = create_results_folder()
    else:
        results_folder = output_dir
        results_folder.mkdir(parents=True, exist_ok=True)

    for provider_id, provider in PROVIDERS.items():
        report, model = review_with_model(
            provider_id, provider, system_prompt, article_and_rubric
        )
        result_path = results_folder / f"{provider_id}.md"
        result_path.write_text(report, encoding="utf-8")
        print(f"Resultado de {provider['name']} ({model}) salvo em {result_path}")

    return results_folder


if __name__ == "__main__":
    gerar_resultados()
