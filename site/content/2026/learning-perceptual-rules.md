+++
title = "Learning a Visual Grammar from Natural Images"
# Temporary date: replace with the final committee signature date.
date = 2026-12-02
draft = true

[taxonomies]
areas = ["Artificial Intelligence"]
tags = ["visual perception", "masked autoencoders", "Gestalt principles"]

[extra]
author = {name = "Tianqin Li", url = ""}
committee = [
    {name = "TODO: CSD faculty reviewer", url = ""},
    {name = "TODO: SCS or additional CSD faculty reviewer", url = ""},
    {name = "TODO: doctoral student reviewer who passed writing skills", url = ""}
]
+++

**What does an AI model learn from images?** Consider a face. A model might learn what individual parts—eyes, a nose, and a mouth—look like. It might also learn how those parts are usually arranged: the eyes sit side by side, the nose is below them, and the mouth is below the nose. These are two kinds of visual knowledge: **what the parts look like** and **how the parts fit together**. We use *visual grammar* to describe learned expectations about these relationships.

Our earlier work explored the first kind of knowledge: **learning representations of visual parts**. In [MoCA](https://openreview.net/pdf?id=lY0-7bj0Vfz), we used online clustering to learn a memory of visual prototypes that could be retrieved through attention and reused during image generation. In our previous work on [activation sparsity](https://neurips.cc/virtual/2023/poster/71682), limiting the number of active neurons encouraged the emergence of representations of object parts and subparts.

The current study  focuses on the second kind of knowledge: **which relationships between parts guide a model’s completion, how competing relationships are prioritized, and how visual experience shapes those preferences**.

**Human vision has to work with a limited view of the world.** We cannot inspect every detail at once, our attention is selective, and objects often block one another. Interpreting these partial views depends on relationships between the visible parts. There are also gaps in the eyes themselves: each **retina**, the light-sensitive layer at the back of the eye, has a natural [blind spot](https://pubmed.ncbi.nlm.nih.gov/17034833/) where the optic nerve leaves and no light-sensitive cells are present. **Even with the other eye covered, surrounding colors and patterns can appear to continue across this gap.** This is **perceptual filling-in**: the appearance of information that the eye does not directly record there.

<p style="display:grid;grid-template-columns:minmax(0,54fr) minmax(0,46fr);align-items:center;gap:clamp(12px,3vw,28px);width:88%;max-width:720px;margin:1.5rem auto;padding:0;line-height:0;">
<img src="https://upload.wikimedia.org/wikipedia/commons/1/15/1413_Structure_of_the_Eye.jpg" alt="Cross-section of the human eye, showing the retina, optic nerve, and optic disc labeled as the blind spot" style="display:block;width:100%;height:auto;"/>
<img src="https://upload.wikimedia.org/wikipedia/commons/6/65/A_close_up_view_of_two_horses_behind_a_fence_%281%29.jpg" alt="Two horses partly hidden behind horizontal wooden fence rails" style="display:block;width:100%;height:auto;"/>
</p>

*Two sources of missing visual information. Left: the optic disc has no light-sensitive cells where the optic nerve leaves the eye, creating the retinal blind spot. Right: a fence hides parts of the horses, yet we perceive each as a whole animal. Images: [OpenStax College](https://commons.wikimedia.org/wiki/File:1413_Structure_of_the_Eye.jpg) ([CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)); [Ryan Hagerty / U.S. Fish and Wildlife Service](https://commons.wikimedia.org/wiki/File:A_close_up_view_of_two_horses_behind_a_fence_(1).jpg) (public domain).*

The need for completion also arises from occlusion: objects in natural scenes frequently hide parts of one another. In the photograph above, the fence hides parts of the horses' bodies, yet we perceive each horse as a whole animal. Psychologists have studied how people make such connections and described these relationships through **[Gestalt principles](https://doi.org/10.1037/a0029333)** of perceptual grouping and organization. Principles such as good continuation and symmetry describe **abstract, reusable rules for relating parts**, studied across many human perceptual tasks. These provide a way to describe a visual grammar in terms that apply across different objects and arrangements.

**Here, we ask whether these Gestalt rules can emerge in an AI system whose only training signal is to reconstruct missing pixels in natural images from fragmented views.**

We investigate this question using a [masked autoencoder (MAE)](https://doi.org/10.1109/CVPR52688.2022.01553), trained to predict missing pixels in natural images. In our earlier work, we developed the [DiSRT benchmark](https://arxiv.org/pdf/2506.00718?) to test models’ sensitivity to disruptions in the spatial relationships among image parts. MAE-trained representations showed particularly strong sensitivity to these changes, motivating us to ask **which relationships guide MAE’s reconstructions**.

In [our paper](https://arxiv.org/abs/2610.13988), we first examine these forms of Gestalt organization **one at a time**. The aim is to establish which relationships MAE’s completions reflect before asking how those relationships interact. We find completion patterns consistent with good continuation, symmetry, and Kanizsa-type illusory boundaries. These separate tests give us a starting description of the model’s learned visual grammar.

We then ask **which rule takes priority when different rules suggest different completions**. A model might follow continuation in one display and symmetry in another, but this does not tell us how it resolves a disagreement between them. We therefore place local contour continuation and global symmetry in conflict and measure their relative influence on reconstruction. Across the tested shape families, **the original MAE favors global symmetry**. This reveals how the model balances competing relationships when the visible information allows more than one interpretation.

We also examine how visual experience shapes this preference. We continue training on *texform images*, which disrupt recognizable object organization while retaining selected texture and coarse-form information. Compared with matched natural-image training, texform training weakens Kanizsa-type boundary completion and shifts the tested cue conflicts toward local continuation. These results suggest that coherent relationships in natural images help sustain globally organized completion. Internal interventions further identify decoder attention heads that contribute to completion.

These findings suggest that learning to predict missing pixels can give rise to a **visual grammar—abstract, reusable rules for relating visual parts across different objects and arrangements**. The transfer of these relationships from natural photographs to simple lines and shapes suggests that **learning through completion may provide a foundation for abstract visual reasoning**. We begin by examining individual Gestalt principles, then ask how they compete and how visual experience shapes their relative influence.

<div id="which-visual-relationships-guide-completion"></div>

# Testing individual rules of visual completion

## Local continuation

Follow the *collinear gap* example in Figure 1. We mask the gap between them and give the MAE's encoder only the visible patches. Its decoder completes the line across the mask by extending the path suggested by the two nearby fragments, illustrating **local good continuation**.

Compare the *small parallel gap* and *large parallel gap* examples in the same row. When the two parallel segments are only slightly misaligned, the MAE still hallucinates a connection across the masked gap, showing its tendency to good continuation. With a larger misalignment, it fails to complete a continuous line across the gap. The mask stays the same size in both examples.

![Line segments at four orientations. In the horizontal row, a line bridges a small difference in height, while a larger offset leaves a blurred mark between the ends.](./fig-01-contour.png)

*Figure 1 from our paper. Each group shows the original drawing, the masked input, and the reconstruction. Compare the last two reconstructions in each row to see what changes as the segments move out of alignment.*

This preference for a smooth connection between nearby fragments tolerates a small misalignment. With a larger offset, the MAE fails to connect the fragments cleanly.

## Global symmetry

Start with the panel labeled *Symmetric* in Figure 2. The dots on the left and right mirror each other across a vertical axis. We hide one dot on the right, inside the red box. In the four *Shift* panels, the box and the dots around it stay in place. When we move the matching dot on the left up or down, the predicted dot shifts in the same direction inside the box. The response disappears when we disrupt the larger pattern or remove the matching dot.

![Seven symmetric-dot conditions with the same target mask. The predicted dot shifts with its visible partner and disappears when the arrangement is disrupted or the partner is removed.](./fig-02-symmetry.png)

*Figure 2 from our paper. Compare the panels labeled “Shift -12” and “Shift +12.” The predicted dot moves from the upper part of the red box to the lower part.*

The “disrupted” column is particularly useful. If the result came only from copying any isolated dot across the axis, changing the other dots should matter little. The disappearance of the predicted dot suggests that the model uses the broader symmetric arrangement to complete the missing element.

## Long-range contour integration

In vision research, [contour integration](https://pubmed.ncbi.nlm.nih.gov/8447091/) means grouping separate edge fragments into a single path. Figures 3 and 4 ask how much the rest of that path matters when the MAE fills in one missing piece. In both experiments, the ends immediately beside the gap stay fixed.

### Rotating distant fragments

In Figure 3, **the two strokes immediately beside the masked gap remain fixed** in both position and orientation. The red box marks the same masked region in every panel, and we show the MAE's completion inside it. Only the five more distant strokes around the sides and bottom rotate, changing the **global contour arrangement**.

In the aligned condition, the MAE completes a horizontal line inside the red box. As the distant strokes rotate farther from alignment, the horizontal completion gradually fades. At +90°, although the two local strokes remain unchanged, the MAE favors **global symmetry over local continuation**, completing a vertical segment. The global arrangement therefore influences both the strength and the orientation of the completion.

![Circular arrays of strokes with the same target mask and two fixed neighboring strokes. Only five distant strokes rotate, changing the reconstruction inside the mask.](./fig-03-distant-orientation.png)

*Figure 3 from our paper. The mask and its two neighboring strokes are identical across columns. Only the five distant strokes rotate by the indicated angle. The lower row enlarges the prediction inside each red box.*

<div id="fragmentation-and-closure"></div>

### Adding distant gaps

Figure 4 tests how a pattern of distant gaps influences completion. We keep the masked region at the top and the contour immediately beside it fixed while adding gaps along the sides and bottom. The red box shows the MAE's completion. With few distant gaps, the MAE favors **local contour continuation** and completes a line across the mask. As more gaps are added elsewhere, the center of the predicted line becomes lighter, showing an emerging tendency to leave a gap. The enlarged predictions in the bottom row make this change easier to see.

![An irregular contour with zero to eight gaps outside a fixed target mask. With more distant gaps, the reconstructed top segment becomes paler in the center.](./fig-04-fragmentation.png)

*Figure 4 from our paper. The masked region and its neighboring contour stay fixed across all conditions. The enlarged reconstructions show a continuous line with few distant gaps and a lighter central region with more gaps.*

# When local and global rules disagree

<style>
.cue-conflict-figure { float: right; width: 290px; max-width: 42%; margin: 0 0 1rem 1.25rem; }
.cue-conflict-figure img { display: block; width: 100%; height: auto; }
.cue-conflict-figure figcaption { font-size: .85em; line-height: 1.4; }
@media (max-width: 700px) { .cue-conflict-figure { float: none; width: 100%; max-width: 100%; margin: 1rem auto; } }
</style>

<figure class="cue-conflict-figure">
  <a href="./fig-05-cue-conflict.png" target="_blank"><img src="./fig-05-cue-conflict.png" alt="The local reference leaves the cross flat on the left and the circle smooth on the right. The global reference adds a left arm to the cross and a right lobe to the circle. The MAE predicts an arm and a softer lobe."></a>
  <figcaption>Figure 5 from our paper. The middle columns show what each rule predicts for the gray region. The last column shows what the MAE drew. Click to enlarge.</figcaption>
</figure>

Figures 3 and 4 hint that the global arrangement can outweigh local continuation. We now measure this competition more directly with the constructed stimuli in Figure 5, which put local continuation and global symmetry in explicit conflict. These drawings are adapted from experiments on human perception by [Carrigan, Palmer, and Kellman](https://doi.org/10.1037/xhp0000233). Start with the cross in the top row. The gray rectangle hides its left side, but you can see the straight edge of the vertical bar just above and below the mask.

If the MAE follows the **local continuation rule**, it should continue the vertical bar's left edge. The completed shape would have no left arm, as in the *Local reference* column. If it follows the **global symmetry rule**, it should add a left arm to match the visible right arm, producing the full cross in the *Global reference* column.

The bottom row poses the same choice with a curved edge. This time the mask covers the right side of a circle. Continuing the nearby curve gives the circle a smooth right edge. Mirroring the round lobe on the left adds a fourth lobe on the right. This creates a tension between local continuation and global symmetry and its completion reveals which rule it favors more.

The completion results of MAE are shown at the last column. The original MAE draws a left arm on the cross and a round mark where the circle’s fourth lobe would be. These cue-conflict completions show that the MAE favors the perceptual rule of **global symmetry** over local continuation in these examples.

To see how well these examples represent the model’s behavior, we test 72 variants of each shape across three sizes, three mask widths, four rotations, and two contrast polarities. We compare the pixels the MAE predicts inside the mask with each reference using mean squared error (MSE). A lower error means a closer match. The results favor the global reference for both shapes. See [our paper](https://arxiv.org/abs/2610.13988) for the full quantitative results.

# How does visual experience shape this preference?

This preference may reflect the visual regularities the MAE encounters while learning to reconstruct natural images. In this paper, we focus on studying whether the **global organization of the visual parts in natural images** could influence the learned visual grammar. To study the influence of such relationship, we deliberately disrupte these global relationships while perserving local parts and textural information and examine how the model's completion preferences change.

Specifically, we use **texforms**, images designed to preserve selected local texture and parts while disrupting recognizable object organization, following [Li et al. (2025)](https://arxiv.org/abs/2506.00718) to continuely train MAE. As a controlled baseline, we also continuely train MAE from the original checkpoint with matched undistributed natural images. Both training run 500 epochs using a 100k training set with the same training configurations. Below shows the training images of texform (global relationship between visual parts disrupted) and their corresponding normal images. We denote the MAE continuely trained with texform images as **Texform MAE** and the MAE continuely trained with normal images as **Normal MAE**.

![Natural photographs and corresponding texforms, alongside masked cat and person photographs reconstructed by the natural-adapted and texform-adapted MAEs.](./fig-06-texform-examples.png)

*Figure 6 from our paper: the left shows what the two training sets look like; the right shows two natural-image reconstructions under the same masks. The model adapted to texforms loses some coherent parts that the naturally adapted model restores in these examples.*

Here, we show both the completion results comparison between Texform MAE and Normal MAE in natural image examples (Figure 6) and artificial cue-conflict stimuli (Figure 7). Figure 6 (right) illustrates differences in completion following the two training conditions (Normal MAE v.s. Texform MAE). It is clear that normal MAE can successfully reconstruct the structures inside the image, in particular related to global symmetry (the symmetrical eye in the cats and the corresponding arm in the man), whereas the texform trained MAE can't complete these structures. 

We also return to the cross and lobed-circle stimuli to ask whether this change in visual experience shifts reconstruction between competing structural interpretations (Figure 7). Using the same 72 variants per shape and the same reference-based MSE measure, we compare the original and the texform-adapted models. Table 1 in the paper reports all details of the experiments. In Figure 7, we can clearly see that Normal MAE still complete under the global symmetry rule but the Texform MAE switch towards local rule of edge continuation. This suggests that training with texform images actually significantly destory the global symmetry rules the original MAE completion is following. When this rule is gone from the system, MAE falls back to the local good continuation rules.

![Cross and lobed-circle completions from the original, natural-adapted, and texform-adapted MAEs. The texform-adapted predictions move toward the local reference.](./fig-07-adaptation-conflict.png)

*Figure 7 from our paper: both rows use the same visible stimulus and mask across models. The right half makes the effect of changing training images visible. The left half recalls the two competing references.*

**Table 1: Effects of visual experience on local and global completion preferences.**

| Shape | Model | Local-reference MSE (&#8595;)| Global-reference MSE (&#8595;) |
|:------|:------|--------------------:|---------------------:|
| Cross | Original MAE | 0.2245 | **0.0496** |
| Cross | Texform-adapted | **0.0074** | 0.2468 |
| Lobed circle | Original | 0.0735 | **0.0504** |
| Lobed circle | Texform-adapted | **0.0218** | 0.1224 |

*Mean masked-region error across 72 variants per shape, from Table 1 of our paper. Within each row, the lower value indicates closer agreement with that reference.*

# Does the effect extend to illusory boundaries?

The effect of visual experience extends beyond cross and lobed-circle stimuli to **Kanizsa** illusions. It has been a long interests to see the Kanizsa illusions as we human does using the advanced AI models. Here, we first show that if induced by proper masking, MAE can complete the gap of the Kanisza illusory contours. When the gaps between inducers are masked, the naturally adapted MAE predicts boundary-like pixels along them. Rotating only the lower inducers weakens the predicted upper boundary. This shows that the seeing Kanizsa illusory contours is a joint effort between local perceptual rules and global relationships between visual parts.

<figure style="width: 100%; margin: 1.25rem auto;">
  <img style="display: block; width: 90%; max-width: 520px; height: auto; margin: 0 auto;" src="./fig-08-kanizsa-context.png" alt="Two Kanizsa displays with the same upper inducers and mask. Rotating the lower inducers weakens the reconstructed upper boundary.">
  <figcaption style="width: 100%; margin: 0.5rem 0 0;">Figure 8 from our paper: the red boxes highlight the upper predicted boundary. Only the lower inducers change between rows, so the change in the upper response cannot be attributed to a different upper local input.</figcaption>
</figure>

We next examine whether continue pretraining MAE on texform data (global relationship disrupted) could influence the Kanizsa illusion completion. To further stress test the system, we modify the Kanizsa illusion to form the *curved Kanizsa* testset, where the illusory contour is bended inward to form a concave square illusion or bended outward to form a convex floating square (Figure 9). We mask the stimuli and ask the Normal MAE and Texform MAE to complete the illusory contours. In Figure 9, we can see clearly that the capability of completing the illusory contour is significantly weakened when finetuned with global relationship disrupted (Texform-ft) v.s. the capability is preserved if finetuned with normal images (Normal-ft).

![Concave and convex Kanizsa stimuli, masks, reconstructions, and edge overlays for natural-adapted and texform-adapted models.](./fig-09-curved-kanizsa.png)

*Figure 9 from our paper: the overlays compare detected edges with the target arcs. Cyan is the target contour, orange a detected edge, and magenta exact pixel overlap. The examples show why measuring the boundary's position is useful in addition to judging a reconstruction by eye.*

The study goes beyond one or two configurations. It tests 20 curved Kanizsa configurations, combining four inducer sizes with five boundary shapes from concave to convex. We also come up with quantatitive measurements to evaluate the illusory contour completion performance: edge detection near the target, distance from the target, and image-gradient strength along it. The three measurements answer different questions. Boundary F1 measures how well the detected and target contours match, allowing a two-pixel tolerance; higher is better. Boundary distance measures how far apart those contours are; lower is better. Gradient strength measures the intensity transition near the target, regardless of whether an edge detector traces a clean line. Using these metrics, we can quantatitively show that the Normal MAE produces more accurate and stronger boundaries, whereas the Texform MAE produce significantly weaken and unclear illusory boundary when induced by the same masks. These tests further suggest that coherent relationships in training images help sustain globally organized completion.

| Model | Boundary F1 (higher is better) | Boundary distance (lower is better) | Gradient strength (higher is better) |
|:------|------------------------------:|---------------------------------------------:|------------------:|
| Normal MAE  | **0.516** | **4.086 px** | **0.152** |
| Texform MAE  | 0.263 | 6.293 px | 0.043 |

*Means across 20 stimulus configurations, from Table 2 of our paper.*

# Looking inside the decoder: division of labors for different rules

The reconstructions tell us the model's completion behavior, but can we profile how the internal components are contributing to this behavior? We examine the natural image trained MAE, particularly the 128 attention heads of the decoder (As previous research suggests the attention heads as functional units of the transformers). We perform head ablation studies for each individual heads across many different completion tasks. Here, we first demonstrate the contour completion task and leave other perceptual completion tasks to the appendix Figure 17 of the paper (e.g. the global/local cue-conflict, Kanizsa illusion etc). For contour completion in Figure 10, We manipulate the context to form aligned examples (Figure 10 left), and mis-aligned disrupted examples (Figure 10 right) and ask the model to complete the center masked region (red box). We rank heads by replacing their activations between aligned and disrupted inputs. Roughly, a head scores high if swapping its activity changes the target reconstruction in the expected direction. 

We then ablate top-k heads jointly based on this ranking and observe the behavior changes in the completioin. As shown in Figure 10, when we gradually ablate top-k heads, the completed pattern transits gradually from the aligned completion to disrupted completion results. 

![Aligned and disrupted contour stimuli with reconstructed target patches after ablating zero, one, eight, or sixteen selected decoder heads.](./fig-10-head-ablation.png)

*Figure 10 from our paper: the enlarged patches on the right show how the predicted line fades as selected heads are removed.*

We also profile in a similar fashion for other perceptual completion tasks. Interestingly, the attention head contribution profile varies for different tasks and also the metrics the pattern completion is evaluated on. This suggest that there is a diverse division of labor among the attention heads for different pattern completion rules. In the Figure 11, we show the cross comparison among different head rankings for the tasks and metrics. Some task rankings are correlated, but others are highly orthogonal. 

![Heat maps comparing decoder-head rankings for Kanizsa boundary metrics, global preference, and contour error. Kanizsa F1 and distance are similar; contour error shares few leading heads.](./fig-11-head-rankings.png)

*Figure 11 from our paper: the left matrix compares rankings over all 128 heads; the right counts overlap among each metric's top 16.*

In summary, the results suggest that different heads may embody different perceptual rules, and there is certain division of labors rather than a monopoly when it comes to generating the completed patterns.

# Conclusion of the study

We show that MAEs trained through self-supervised reconstruction of natural images can complete artificial stimuli in ways consistent with good continuation, symmetry, and Kanizsa-type boundary completion. Changing distant elements while keeping nearby evidence fixed alters reconstruction, demonstrating that these predictions depend on spatial relationships beyond the local neighborhood.

When local continuation and global symmetry predict different missing shapes, the original MAE favors global symmetry. With the architecture and reconstruction objective held fixed, texform continued pretraining shifts both tested shape families toward local continuation. These results suggest that the global spatial structure of natural images contributes to the relative preference of global completion principle over local continuation rule.

Finally, activation replacement and held-out ablations identify decoder heads that contribute to various perceptual principles. Head-contribution profiles differ across perceptual tasks, suggesting task-dependent diverse contributions within the decoder. These findings motivate further investigation into how computations learned through natural-image reconstruction support Gestalt-like completion outside its training distribution.

# Broader research scope and future directions

This study is part of a broader investigation into how visual systems learn and use structure. Our earlier work on [activation sparsity](https://neurips.cc/virtual/2023/poster/71682) and [MoCA](https://openreview.net/pdf?id=lY0-7bj0Vfz) explored the emergence and reuse of visual parts. [DiSRT benchmark](https://arxiv.org/pdf/2506.00718?) extended this investigation to models' sensitivity to the spatial organization of those parts. Here, we decode the exact visual grammar used during the model's perceptual completion behavior: which relationships guide predictions of missing information, and how visual experience changes their relative influence. These studies trace a progression from learning visual components to understanding the relationships that connect them.

The broader hypothesis is that reusable parts and relationships provide an efficient basis for interpreting the visual world. Learning these relationships may enable a system to recognize unfamiliar configurations with less experience and infer hidden structure from limited visual evidence, thereby supporting rapid and accurate performance across everyday visual tasks.

These potential advantages motivate a complementary question: what learning conditions favor the emergence of visual grammar? Our MAE experiments provide a starting point: a model trained to reconstruct missing information produces completions guided by relationships among visible parts. This raises the possibility that the need to interpret a partially observed world encourages such relationships to develop.

One direction my of thesis is to see how these learned grammar can be integrated into the interactive perceptual process in a theoretical neuroscience framework. Lee and Mumford's [hierarchical Bayesian framework](https://www.cs.cmu.edu/afs/cs/academic/class/15883-f17/readings/lee-2003.pdf) proposes that recurrent interactions allow higher-level interpretations and local sensory evidence to constrain one another. Future work could examine whether learned visual relationships provide structural expectations that help resolve competing interpretations, connecting the learned visual grammar and symbolic rules to a broader account of interactive perceptual organization.

Furthermore, the interaction between sensory evidence and structural expectations could not only help organize the internal perception, but also guide how the visual system gathers new information. In active vision research, the knowledge on the relationships among visual parts could help determine where to look next, while each observation refines the system's interpretation. Understanding such active information gathering mechansim could help explain how biological vision perceive reliably with limited sensory access and efficient computing power in a complex, dynamic and time-sensitive environment.

*This post is based on joint work with Isaac Lin, Leiran Song, and Tai Sing Lee, presented in [Learning Perceptual Rules in a Fragmented Visual World](https://arxiv.org/abs/2610.13988).*
