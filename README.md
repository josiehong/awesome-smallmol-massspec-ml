# Awesome Machine Learning in Small Molecules Mass Spectrometry

[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

[<img src="./logo.png" align="right" width="100">](https://github.com/JosieHong/awesome-mass-spectrometry-ml "from emoji kitchen")

> Mass spectrometry, also called mass spec, is an analytical technique that is used to measure the mass-to-charge ratio of ions. The results are presented as a mass spectrum, a plot of intensity as a function of the mass-to-charge ratio.  
> 
> *from [Wikipedia](https://en.wikipedia.org/wiki/Mass_spectrometry)*

Machine learning papers with code for small-molecule mass spectrometry and chromatography, plus the datasets they use. The list is curated, not complete (see the [selection policy](PRUNING.md)). [Contributions](contributing.md) are welcome.

The field has grown quickly: papers in this list and its [archive](archive/) were cited about 15,000 times in 2026, up from about 1,700 in 2020 ([OpenAlex](https://openalex.org)).

<p align="center">
  <img src="./pruning/figures/growth.png" width="600">
</p>

## Contents

* [Databases](#databases)
    * [Molecular properties](#data-molecular-prop)
    * [Mass spectrometry](#data-molecular-msms)
    * [Retention time](#data-molecular-rt)
    * [Collision cross section](#data-molecular-ccs)
* [Papers](#papers)
    * [Survey/Review papers](#surveyreview-papers)
    * [Discussions in databases](#discussions-in-databases)
    * [Small molecular representation learning](#small-molecular-representation-learning)
        * [Point-based (or quantum-based) methods](#point-based-or-quantum-based-methods)
        * [Graph-based methods](#graph-based-methods)
        * [Sequence-based methods](#sequence-based-methods)
    * [Mass spectrometry-related properties prediction](#ms_prop_prediction)
        * [Tandem mass spectra prediction](#msms-predicton)
        * [Retention time prediction](#retention-time-prediction)
        * [Collision cross section prediction](#collision-cross-section-prediction)
        * [Adduct ion formation prediction](#adduct-prediction)
    * [Mass spectra representation learning and matching](#mass-spectra-representation-learning-and-matching)
    * [Mass spectra peak annotation/assignment](#mass-spectra-peak-annotationassignment)
    * [Chemical formula prediction from mass spectra](#chemical-formula-prediction-from-mass-spectra)
    * [De novo molecular structure elucidation from MS/MS spectra](#de-novo-molecular-structure-elucidation-from-msms-spectra)
* [Machine learning in small molecules chromatography](#machine-learning-in-small-molecules-chromatography)
* [Related awesome lists](#related-awesome-lists)


## Databases

**Molecular properties (background)**: <a id="data-molecular-prop"></a>

| Database | Size | Note |
|----------|------|------|
| [OC20 & OC22](https://opencatalystproject.org/) | 1.3M relaxations (260M DFT calculations) | Benchmark for AI-driven catalyst discovery with DFT-computed energies and forces for surface–adsorbate systems |
| [QM9](https://www.nature.com/articles/sdata201422) | 134,000 molecules | Geometric, energetic, electronic, and thermodynamic properties of stable CHONF small molecules |
| [GEOM](https://nature.com/articles/s41597-022-01288-4) | 450,000+ molecules (37M conformations) | Conformational ensembles generated via advanced sampling and semi-empirical DFT |
| [MD17 & MD22](http://www.sgdml.org/) | 7 biomolecular systems (42–370 atoms) | Molecular dynamics trajectories with PBE+MBD energies and forces, sampled at 400–500 K |
| [PCQM4Mv2](https://ogb.stanford.edu/docs/lsc/pcqm4mv2/) | ~3.7M molecules | Benchmark for HOMO-LUMO gap prediction derived from PubChemQC |
| [MoleculeNet](https://moleculenet.org/) | 700,000+ molecules | Benchmark suite for molecular property prediction, integrated into DeepChem |

**MS/MS**: <a id="data-molecular-msms"></a>

| Database | Size | Note |
|----------|------|------|
| [MassSpecGym](https://github.com/pluskal-lab/MassSpecGym) | 19K molecules (231K spectra) | Benchmark for MS/MS-based molecular discovery and identification; v1.5 fixes evaluation pitfalls and adds analog-filtered pretraining sets (up to 50M molecules) ([paper](https://arxiv.org/abs/2606.19624)) |
| [NIST23](https://www.sisweb.com/software/nist-msms.htm) | 399,267 molecules (2,374,064 spectra) | Curated MS/MS spectral library with search software |
| [MoNA](https://mona.fiehnlab.ucdavis.edu/) | 2,061,612 spectral records | Open-access repository of experimental, in-silico, and user-contributed mass spectra |
| [GNPS](https://gnps.ucsd.edu/ProteoSAFe/static/gnps-splash.jsp) | Community-curated | Web-based platform for community-wide sharing, organization, and analysis of MS/MS data |
| [HMDB 5.0](https://hmdb.ca/downloads) | 220,945 metabolite entries | Human Metabolome Database with experimental MS/MS spectra for endogenous metabolites |

**EAD MS/MS**: <a id="data-molecular-ead"></a>

| Database | Size | Note |
|----------|------|------|
| [CIeaD](https://pubs-acs-org.proxyiub.uits.iu.edu/doi/10.1021/jasms.5c00329) | 2,305 phytochemicals (13,887 spectra) | Complementary CID and EAD spectra for phytochemicals at multiple collision energies |
| [MultiMS2](https://github.com/zamboni-lab/MultiMS2) | N/A | Multi-modal MS2 spectra across fragmentation modes (CID, EAD, EID) and collision energies |
| [MS-DIAL 5](https://www-nature-com.proxyiub.uits.iu.edu/articles/s41467-024-54137-w) | 716 small molecules, 65 lipids | EAD spectral library for lipids enabling structural characterization of isomers |

**Retention time**: <a id="data-molecular-rt"></a>

| Database | Size | Note |
|----------|------|------|
| [METLIN-SMRT](https://www.nature.com/articles/s41467-019-13680-7) | 80,038 molecules | Experimental reverse-phase chromatography retention times for small molecules |
| [RepoRT](https://chemrxiv.org/engage/chemrxiv/article-details/64a5a08c9ea64cc1677e120f) | 8,809 molecules (88,325 RT entries) | Multi-column collection spanning 49 chromatographic columns under varied mobile phase conditions |
| [HSM3](https://www.sciencedirect.com/science/article/pii/S0021967324005016) | 75 compounds (43,329 measurements) | Retention measurements across 13 RP stationary phases for modeling reversed-phase LC selectivity |

**Collision cross section**: <a id="data-molecular-ccs"></a>

| Database | Size | Note |
|----------|------|------|
| [AllCCS](https://www.nature.com/articles/s41467-020-18171-8) | 1.6M molecules (5,000+ experimental; ~12M calculated CCS values) | Experimental and calculated CCS values for small molecules |
| [AllCCS2](https://pubs.acs.org/doi/10.1021/acs.analchem.3c02267) | 4,326 molecules (10,384 records) | Expanded AllCCS with standardized CCS values and confidence scores |
| [METLIN-CCS](https://www.nature.com/articles/s41592-023-02078-5) | 27,000+ standards (79 chemical classes) | CCS values from ion mobility spectrometry across diverse chemical classes |
| [CCSBase](https://ccsbase.net/) | Not specified | Integrated CCS database from multiple sources with an ML-based prediction model |


## Papers

### Survey/Review papers

- [ChemRxiv 2026] Kretschmer, Fleming, Michael Witting, and Sebastian Böcker. [Retention Time Prediction for Small Molecule Liquid Chromatography: From Direct Prediction to Transferable Models](https://doi.org/10.26434/chemrxiv.15013588/v1)
- [Annu. Rev. Anal. Chem. 2025] Hong, Yuhui, et al. [Machine Learning in Small-Molecule Mass Spectrometry](https://www.annualreviews.org/content/journals/10.1146/annurev-anchem-071224-082157)
- [J. Am. Soc. Mass Spectrom. 2024] Nguyen, Julia, et al. [Advancing the Prediction of MS/MS Spectra Using Machine Learning](https://pubs.acs.org/doi/10.1021/jasms.4c00154)  
- [IJCAI 2023] Xia, Jun, et al. [A Systematic Survey of Chemical Pre-trained Models](https://www.ijcai.org/proceedings/2023/760)
- [IJCAI 2023] Guo, Zhichun, et al. [Graph-based Molecular Representation Learning](https://doi.org/10.24963/ijcai.2023/744)
- [Metabolomics 2022] Bittremieux, Wout, Mingxun Wang, and Pieter C. Dorrestein. [The critical role that spectral libraries play in capturing the metabolomics community knowledge](https://link.springer.com/article/10.1007/s11306-022-01947-y)
- [TrAC 2021] Debus, Bruno, et al. [Deep learning in analytical chemistry](https://www.sciencedirect.com/science/article/pii/S016599362100282X)
- [JCIM 2023] Zhang, Ziqiao, et al. [Can Pre-trained Models Really Learn Better Molecular Representations for AI-aided Drug Discovery?](https://pubs.acs.org/doi/10.1021/acs.jcim.3c01707)
- [NeurIPS 2022] Sun, Ruoxi, et al. [Does GNN Pretraining Help Molecular Representation?](https://proceedings.neurips.cc/paper_files/paper/2022/hash/4ec360efb3f52643ac43fda570ec0118-Abstract-Conference.html)
- [Anal. Chem. 2021] Gritti, Fabrice. [Perspective on the Future Approaches to Predict Retention in Liquid Chromatography](https://doi.org/10.1021/acs.analchem.0c05078)
- [Brief. Bioinform. 2021] Krettler, Christoph A., et al. [A map of mass spectrometry-based in silico fragmentation prediction and compound identification in metabolomics](https://doi.org/10.1093/bib/bbab073)
- [Nat. Mach. Intell. 2021] Atz, Kenneth, et al. [Geometric deep learning on molecular representations](https://doi.org/10.1038/s42256-021-00418-8)
- [J. Cheminform. 2013] Scheubert, Kerstin, et al. [Computational mass spectrometry for small molecules](https://jcheminf.biomedcentral.com/articles/10.1186/1758-2946-5-12)

### Discussions in databases

- [J. Cheminform. 2026] Wang, Yufeng, et al. [How well can off-the-shelf LLMs elucidate molecular structures from mass spectra using chain-of-thought reasoning?](https://doi.org/10.1186/s13321-026-01234-1) [\[code\]](https://github.com/Airscker/DDP-benchmark)
- [arXiv 2026] [MassSpecGym v1.5] Liu, Hongxuan, et al. [MassSpecGym in the Wild: Uncovering and Correcting Evaluation Pitfalls in AI-Driven Molecule Discovery](https://arxiv.org/abs/2606.19624) [\[code\]](https://github.com/pluskal-lab/MassSpecGym)
- [J. Am. Soc. Mass Spectrom. 2026] Giné, Roger, et al. [Benchmarking MS/MS Featurization Strategies for Machine Learning-Driven Metabolite Structure Annotation](https://doi.org/10.1021/jasms.5c00428) [\[code\]](https://github.com/RogerGinBer/benchmark_ms2_featurization)
- [Nat. Commun 2025] Kretschmer, Fleming, et al. [Coverage bias in small molecule machine learning](https://www.nature.com/articles/s41467-024-55462-w) [\[code\]](https://github.com/boecker-lab/myopic-mces-data)
- [Anal. Chem. 2024] Hoang, Corey, et al. [Tandem Mass Spectrometry across Platforms](https://pubs.acs.org/doi/10.1021/acs.analchem.3c05576)
- [J. Cheminform. 2024] Jonge, Niek De, et al. [Reproducible MS/MS library cleaning pipeline in matchms](https://doi.org/10.1186/s13321-024-00878-1) [\[code\]](https://github.com/matchms/matchms)
- [JCIM 2022] Bremer, Parker Ladd, et al. [How Well Can We Predict Mass Spectra from Structures? Benchmarking Competitive Fragmentation Modeling for Metabolite Identification on Untrained Tandem Mass Spectra](https://doi.org/10.1021/acs.jcim.2c00936) [\[code\]](https://github.com/plbremer/cfmid_2)

### Small molecular representation learning

Models are grouped by what they encode. Point-based (or quantum-based) methods use atoms and their 3D positions; graph-based methods also encode bonds as edges; sequence-based methods read strings such as SMILES. Graph-based methods are split further into self-supervised and supervised learning.

**Point-based (or quantum-based) methods** <a id="point-based-or-quantum-based-methods"></a>

- [Nat. Commun 2024] Wang, Yusong, et al. [Enhancing geometric representations for molecules with equivariant vector-scalar interactive message passing](https://doi.org/10.1038/s41467-023-43720-2) [\[code\]](https://github.com/microsoft/AI2BMD/tree/ViSNet)
- [ICLR 2023] Zhou, Gengmo, et al. [Uni-mol: A universal 3d molecular representation learning framework](https://chemrxiv.org/engage/chemrxiv/article-details/6402990d37e01856dc1d1581) [\[code\]](https://github.com/dptech-corp/Uni-Mol)
- [PMLR 2021] Schütt, Kristof, et al. [Equivariant message passing for the prediction of tensorial properties and molecular spectra](https://proceedings.mlr.press/v139/schutt21a.html?ref=https://githubhelp.com) [\[code\]](https://github.com/atomistic-machine-learning/schnetpack)
- [NeurIPS 2017] Schütt, Kristof, et al. [Schnet: A continuous-filter convolutional neural network for modeling quantum interactions](https://proceedings.neurips.cc/paper/2017/hash/303ed4c69846ab36c2904d3ba8573050-Abstract.html) [\[code\]](https://github.com/atomistic-machine-learning/SchNet)

<details>
<summary>More papers (2)</summary>

- [J. Cheminform. 2024] Dobbelaere, Maarten R., et al. [Geometric deep learning for molecular property predictions with chemical accuracy across chemical space](https://doi.org/10.1186/s13321-024-00895-0) [\[code\]](https://github.com/mrodobbe/chemperium/)
- [NeurIPS 2022] [So3krates] Frank, Thorben, et al. [So3krates: Equivariant Attention for Interactions on Arbitrary Length-Scales in Molecular Systems](https://doi.org/10.52202/068431-2132) [\[code\]](https://github.com/thorben-frank/mlff)

</details>

**Graph-based methods** <a id="graph-based-methods"></a>

*Self-Supervised Learning:*

- [ICLR 2025] [MolSpectra] Liang, Wang,, et al. [MolSpectra: Pre-training 3D Molecular Representation with Multi-modal Energy Spectra](https://doi.org/10.48550/arxiv.2502.16284) [\[code\]](https://github.com/AzureLeon1/MolSpectra)
- [ICLR 2023] [Mole-BERT] Xia, Jun, et al. [Mole-bert: Rethinking pre-training graph neural networks for molecules](https://openreview.net/forum?id=jevY-DtiZTR) [\[code\]](https://github.com/junxia97/Mole-BERT/tree/2feff8a33e3634b66b7408e2e2780fc9d960909f)
- [ICLR 2023 (spotlight)] [GNS TAT] Zaidi, Sheheryar, et al. [Pre-training via denoising for molecular property prediction](https://arxiv.org/abs/2206.00133) [\[code\]](https://github.com/shehzaidi/pre-training-via-denoising)
- [Nat. Mach. Intell. 2023] Yin, Fang, et al. [Knowledge graph-enhanced molecular contrastive learning with functional prompt](https://doi.org/10.1038/s42256-023-00654-0) [\[code\]](https://github.com/HICAI-ZJU/KANO)
- [ICLR 2022] [GraphMVP] Liu, Shengchao, et al. [Pre-training molecular graph representation with 3d geometry](https://arxiv.org/abs/2110.07728) [\[code\]](https://github.com/chao1224/GraphMVP)
- [Nat. Mach. Intell. 2022] Wang, Yuyang, et al. [Molecular contrastive learning of representations via graph neural networks](https://doi.org/10.1038/s42256-022-00447-x) [\[code\]](https://github.com/yuyangw/MolCLR)
- [NeurIPS 2020] [GROVER] Rong, Yu, et al. [Self-supervised graph transformer on large-scale molecular data](https://proceedings.neurips.cc/paper/2020/hash/94aef38441efa3380a3bed3faf1f9d5d-Abstract.html) [\[code\]](https://github.com/tencent-ailab/grover)
- [JCIM 2025] [KGG] To, Van-Thinh, et al. [KGG: Knowledge-Guided Graph Self-Supervised Learning to Enhance Molecular Property Predictions](https://doi.org/10.1021/acs.jcim.5c01068) [\[code\]](https://github.com/ThinhUMP/KGGraph)
- [Bioinformatics 2025] [CSGL] Li, Anchen, et al. [CSGL: chemical synthesis graph learning for molecule representation](https://doi.org/10.1093/bioinformatics/btaf355) [\[code\]](https://github.com/li-2023/CSGL)
- [ICLR 2025] [DenoiseVAE] Liu, Yurou, et al. [DenoiseVAE: Learning Molecule-Adaptive Noise Distributions for Denoising-based 3D Molecular Pre-training](https://proceedings.iclr.cc/paper_files/paper/2025/hash/37e9e62294ff6607f6f7c170cc993f2c-Abstract-Conference.html) [\[code\]](https://github.com/liuyurou1/DenoiseVAE)
- [ICLR 2025] An, Junyi, et al. [Equivariant Masked Position Prediction for Efficient Molecular Representation](https://doi.org/10.48550/arxiv.2502.08209) [\[code\]](https://github.com/ajy112/EMPP)
- [PLoS Comput. Biol. 2025] Chen, Mukun, et al. [Knowledge-aware contrastive heterogeneous molecular graph learning](https://doi.org/10.1371/journal.pcbi.1013008) [\[code\]](https://github.com/JaredCod/KCHML)
- [NeurIPS 2021] [GemNet] Gasteiger, Johannes, et al. [Gemnet: Universal directional graph neural networks for molecules](https://proceedings.neurips.cc/paper/2021/hash/35cf8659cfcb13224cbd47863a34fc58-Abstract.html) [\[code\]](https://github.com/TUM-DAML/gemnet_pytorch)

<details>
<summary>More papers (19)</summary>

- [ICLR 2023] [GeoSSL-DDM] Liu, Shengchao, et al. [Molecular geometry pretraining with se (3)-invariant denoising distance matching](https://arxiv.org/abs/2206.13602) [\[code\]](https://github.com/chao1224/GeoSSL)
- [ICML 2022] Stark, Hannes, et al. [3D Infomax improves GNNs for Molecular Property Prediction](https://doi.org/10.48550/arxiv.2110.04126) [\[code\]](https://github.com/HannesStark/3DInfomax)
- [ICLR 2020] [InfoGraph] Sun, Fan-Yun, et al. [Infograph: Unsupervised and semi-supervised graph-level representation learning via mutual information maximization](https://arxiv.org/abs/1908.01000) [\[code\]](https://github.com/sunfanyunn/InfoGraph)
- [Brief. Bioinformatics 2024] Zhen, Wang, et al. [BatmanNet: bi-branch masked graph transformer autoencoder for molecular representation](https://academic.oup.com/bib/article/25/1/bbad400/7455246) [\[code\]](https://github.com/wz-create/BatmanNet)
- [Brief. Bioinform. 2024] [DGCL] Jiang, Xiuyu, et al. [DGCL: dual-graph neural networks contrastive learning for molecular property prediction](https://doi.org/10.1093/bib/bbae474) [\[code\]](https://github.com/Sysuzqs/DGCL)
- [JCIM 2024] Xie, Jiancong, et al. [Self-Supervised Contrastive Molecular Representation Learning with a Chemical Synthesis Knowledge Graph](https://doi.org/10.1021/acs.jcim.4c00157) [\[code\]](https://github.com/biomed-AI/ReaKE)
- [IJCAI 2024] Xiang, Hongxin, et al. [An Image-enhanced Molecular Graph Representation Learning Framework](https://doi.org/10.24963/ijcai.2024/675) [\[code\]](https://github.com/HongxinXiang/IEM)
- [AAAI 2023] Jiao, Rui, et al. [Energy-Motivated Equivariant Pretraining for 3D Molecular Graphs](https://doi.org/10.1609/aaai.v37i7.25978) [\[code\]](https://github.com/jiaor17/3D-EMGP)
- [NeurIPS 2023] Liu, Zhiyuan, et al. [Rethinking Tokenizer and Decoder in Masked Graph Modeling for Molecules](https://doi.org/10.52202/075280-1125) [\[code\]](https://github.com/syr-cn/SimSGT)
- [KDD 2023] Wang, Xu, et al. [Automated 3D Pre-Training for Molecular Property Prediction](https://doi.org/10.1145/3580305.3599252) [\[code\]](https://github.com/LARS-research/3D-PGT)
- [NeurIPS 2023] Wang, Hanchen, et al. [Evaluating Self-Supervised Learning for Molecular Graph Embeddings](https://doi.org/10.52202/075280-2977) [\[code\]](https://github.com/hansen7/MolGraphEval)
- [NeurIPS 2023] Luong, Kha-Dinh, et al. [Fragment-based Pretraining and Finetuning on Molecular Graphs](https://doi.org/10.52202/075280-0771) [\[code\]](https://github.com/lvkd84/GraphFP)
- [Bioinformatics 2023] [3DGCL] Moon, Kisung, et al. [3D graph contrastive learning for molecular property prediction](https://academic.oup.com/bioinformatics/article/39/6/btad371/7192173) [\[code\]](https://github.com/moonkisung/3DGCL)
- [AAAI 2022] [GeomGCL] Li, Shuangli, et al. [GeomGCL: Geometric Graph Contrastive Learning for Molecular Property Prediction](https://doi.org/10.1609/aaai.v36i4.20377) [\[code\]](https://github.com/agave233/GeomGCL)
- [AAAI 2022] Yin, Fang, et al. [Molecular Contrastive Learning with Chemical Element Knowledge Graph](https://doi.org/10.1609/aaai.v36i4.20313) [\[code\]](https://github.com/ZJU-Fangyin/KCL)
- [KDD 2022] [KPGT] Li, Han, et al. [KPGT: Knowledge-Guided Pre-training of Graph Transformer for Molecular Property Prediction](https://doi.org/10.1145/3534678.3539426) [\[code\]](https://github.com/lihan97/KPGT)
- [KDD 2022] Zhu, Jinhua, et al. [Unified 2D and 3D Pre-Training of Molecular Representations](https://doi.org/10.1145/3534678.3539368) [\[code\]](https://github.com/teslacool/UnifiedMolPretrain)
- [NeurIPS 2021] [MGSSL] Zhang, Zaixi, et al. [Motif-based graph self-supervised learning for molecular property prediction](https://arxiv.org/abs/2110.00987) [\[code\]](https://github.com/zaixizhang/MGSSL)
- [KDD 2021] [MoCL] Sun, Mengying, et al. [MoCL: Data-driven Molecular Fingerprint via Knowledge-aware Contrastive Learning from Molecular Graph](https://doi.org/10.1145/3447548.3467186) [\[code\]](https://github.com/illidanlab/MoCL-DK)

</details>

*Supervised Learning*

- [Nat. Mach. Intell. 2025] Li, Longlong, et al. [Kolmogorov–Arnold graph neural networks for molecular property prediction](https://doi.org/10.1038/s42256-025-01087-7) [\[code\]](https://github.com/LongLee220/KA-GNN)
- [Nat. Mach. Intell. 2025] Boiko, Daniil A., et al. [Advancing molecular machine learning representations with stereoelectronics-infused molecular graphs](https://doi.org/10.1038/s42256-025-01031-9) [\[code\]](https://github.com/gomesgroup/simg)
- [Nat. Commun 2024] Buterez, David, et al. [Transfer learning with graph neural networks for improved molecular property prediction in the multi-fidelity setting](https://doi.org/10.1038/s41467-024-45566-8) [\[code\]](https://github.com/davidbuterez/multi-fidelity-gnns-for-drug-discovery-and-quantum-mechanics)
- [Nat. Commun 2024] [MolE] Méndez‐Lucio, Oscar, et al. [MolE: a foundation model for molecular graphs using disentangled attention](https://doi.org/10.1038/s41467-024-53751-y) [\[code\]](https://github.com/recursionpharma/mole_public)
- [J. Cheminform. 2024] [MolPROP] Rollins, Zachary A., et al. [MolPROP: Molecular Property prediction with multimodal language and graph fusion](https://doi.org/10.1186/s13321-024-00846-9) [\[code\]](https://github.com/Merck/MolPROP)
- [NeurIPS 2024] Sypetkowski, Maciej, et al. [On the Scalability of GNNs for Molecular Graphs](https://doi.org/10.52202/079017-0626) [\[code\]](https://github.com/datamol-io/graphium)
- [Nat. Mach. Intell. 2022] [GEM] Fang, Xiaomin, et al. [Geometry-enhanced molecular representation learning for property prediction](https://www.nature.com/articles/s42256-021-00438-4) [\[code\]](https://github.com/PaddlePaddle/PaddleHelix/tree/dev/apps/pretrained_compound/ChemRL/GEM)
- [Chem. Mater 2019] [MEGNet] Chen, Chi, et al. [Graph networks as a universal machine learning framework for molecules and crystals](https://pubs.acs.org/doi/full/10.1021/acs.chemmater.9b01294) [\[preprint\]](https://arxiv.org/abs/1812.05055) [\[code\]](https://github.com/materialsvirtuallab/megnet)
- [PMLR 2017] Gilmer, Justin, et al. [Neural message passing for quantum chemistry](https://proceedings.mlr.press/v70/gilmer17a) [\[code\]](https://github.com/brain-research/mpnn)
- [NeurIPS 2015] [Neural FPs] Duvenaud, David K., et al. [Convolutional networks on graphs for learning molecular fingerprints](https://proceedings.neurips.cc/paper/2015/hash/f9be311e65d81a9ad8150a60844bb94c-Abstract.html) [\[code\]](https://github.com/HIPS/neural-fingerprint)
- [JCIM 2025] [RIGR] Zalte, Akshat Shirish, et al. [RIGR: Resonance-Invariant Graph Representation for Molecular Property Prediction](https://doi.org/10.1021/acs.jcim.5c00495) [\[code\]](https://github.com/akshatzalte/rigr)
- [JCIM 2025] Lu, Min, et al. [Quantum-Embedded Graph Neural Network Architecture for Molecular Property Prediction](https://doi.org/10.1021/acs.jcim.5c01019) [\[code\]](https://qcloud.originqc.com.cn/zh/programming/QPanda)
- [ICLR 2020] [DimeNet] Gasteiger, Johannes, et al. [Directional message passing for molecular graphs](https://arxiv.org/abs/2003.03123) [\[code\]](https://github.com/gasteigerjo/dimenet)
- [ICLR 2025] Wang, Shih-Hsin, et al. [A Theoretically-Principled Sparse, Connected, and Rigid Graph Representation of Molecules](https://proceedings.iclr.cc/paper_files/paper/2025/hash/59ac7b4faef41e5c49d4fee24f3e8fbb-Abstract-Conference.html) [\[code\]](https://github.com/Utah-Math-Data-Science/UnitSphere)
- [ICLR 2022] [SphereNet] Liu, Yi, et al. [Spherical message passing for 3d graph networks](https://arxiv.org/abs/2102.05013) [\[code (implemented in DIG library)\]](https://github.com/divelab/DIG)
- [NeurIPS 2020] [DimeNet++] Klicpera, Johannes, et al. [Fast and uncertainty-aware directional message passing for non-equilibrium molecules](https://arxiv.org/abs/2011.14115) [\[code\]](https://github.com/gasteigerjo/dimenet)

<details>
<summary>More papers (22)</summary>

- [Bioinformatics 2024] Zhao, Bangyi, et al. [Molecular property prediction based on graph structure learning](https://doi.org/10.1093/bioinformatics/btae304) [\[code\]](https://github.com/zby961104/GSL-MPP)
- [AAAI 2023] [Molformer] Wu, Fang, et al. [Molformer: Motif-based transformer on 3d heterogeneous molecular graphs](https://ojs.aaai.org/index.php/AAAI/article/view/25662) [\[code\]](https://github.com/smiles724/Molformer/tree/master)
- [ICLR 2023] Luo, Shengjie, et al. [One Transformer Can Understand Both 2D & 3D Molecular Data](https://doi.org/10.48550/arxiv.2210.01765) [\[code\]](https://github.com/lsj2408/Transformer-M)
- [ICLR 2024] [Long-Short-Range Message-Passing] Li, Yunyang, et al. [Long-Short-Range Message-Passing: A Physics-Informed Framework to Capture Non-Local Interaction for Scalable Molecular Dynamics Simulation](https://doi.org/10.48550/arxiv.2304.13542) [\[code\]](https://github.com/liyy2/LSR-MP)
- [Bioinformatics 2024] Morehead, Alex, et al. [Geometry-complete perceptron networks for 3D molecular graphs](https://doi.org/10.1093/bioinformatics/btae087) [\[code\]](https://github.com/BioinfoMachineLearning/GCPNet)
- [ICML 2024] Hussain, Md. Shamim, et al. [Triplet Interaction Improves Graph Transformers: Accurate Molecular Graph Learning with Triplet Graph Transformers](https://doi.org/10.48550/arxiv.2402.04538) [\[code\]](https://github.com/shamim-hussain/tgt)
- [JCIM 2024] Nguyen, Long D., et al. [From SMILES to Enhanced Molecular Property Prediction: A Unified Multimodal Framework with Predicted 3D Conformers and Contrastive Learning Techniques](https://doi.org/10.1021/acs.jcim.4c01240) [\[code\]](https://github.com/ngphubinh/MM-DTI)
- [JCIM 2024] Zhang, Qingtian, et al. [A New Fingerprint and Graph Hybrid Neural Network for Predicting Molecular Properties](https://doi.org/10.1021/acs.jcim.4c00586) [\[code\]](https://github.com/random-zhang/FGNN.git)
- [Bioinformatics 2024] Wang, Honghao, et al. [Chain-aware graph neural networks for molecular property prediction](https://doi.org/10.1093/bioinformatics/btae574) [\[code\]](https://github.com/Assassinswhh/Molpath)
- [Brief. Bioinform. 2024] [Mix-Key] Jiang, Tianyi, et al. [Mix-Key: graph mixup with key structures for molecular property prediction](https://doi.org/10.1093/bib/bbae165) [\[code\]](https://github.com/josieyi/Mix-Key)
- [ICML 2023] Kosmala, Arthur, et al. [Ewald-based Long-Range Message Passing for Molecular Graphs](https://doi.org/10.48550/arxiv.2303.04791) [\[code\]](https://github.com/arthurkosmala/EwaldMP)
- [Brief. Bioinform. 2023] [HimGNN] Shen, Han, et al. [HimGNN: a novel hierarchical molecular graph representation learning framework for property prediction](https://doi.org/10.1093/bib/bbad305) [\[code\]](https://github.com/UnHans/HimGNN)
- [J. Cheminform. 2023] [ABT-MPNN] Liu, Chengyou, et al. [ABT-MPNN: an atom-bond transformer-based message-passing neural network for molecular property prediction](https://doi.org/10.1186/s13321-023-00698-9) [\[code\]](https://github.com/LCY02/ABT-MPNN)
- [JCIM 2023] Aouichaoui, Adem R.N., et al. [Combining Group-Contribution Concept and Graph Neural Networks Toward Interpretable Molecular Property Models](https://doi.org/10.1021/acs.jcim.2c01091) [\[code\]](https://github.com/gsi-lab/GC-GNN)
- [NeurIPS 2023] Kelvinius, Filip Ekström, et al. [Accelerating Molecular Graph Neural Networks via Knowledge Distillation](https://doi.org/10.52202/075280-1121) [\[code\]](https://github.com/gasteigerjo/ocp/blob/main/DISTILL.md)
- [NeurIPS 2022] [ComENet] Wang, Limei, et al. [ComENet: Towards Complete and Efficient Message Passing for 3D Molecular Graphs](https://openreview.net/forum?id=mCzMqeWSFJ) [\[code (implemented in DIG library)\]](https://github.com/divelab/DIG/blob/b54e27e5660f0a8ba31dbc7d3f056f872b1f3e8e/dig/threedgraph/method/comenet/ocp/README.md)
- [ICLR 2022] [GNS+Noisy Nodes] Godwin, Jonathan, et al. [Simple GNN regularisation for 3D molecular property prediction & beyond](https://arxiv.org/abs/2106.07971) [\[codes\]](https://github.com/Namkyeong/NoisyNodes_Pytorch)
- [ICLR 2022] [MolR] Wang, Hongwei, et al. [Chemical-reaction-aware molecule representation learning](https://arxiv.org/abs/2109.09888) [\[code\]](https://github.com/hwwang55/MolR)
- [Bioinformatics 2022] Wang, Zhengyang, et al. [Advanced graph and sequence neural networks for molecular property prediction and drug discovery](https://doi.org/10.1093/bioinformatics/btac112) [\[code\]](https://github.com/divelab/MoleculeX)
- [Bioinformatics 2022] Ma, Hehuan, et al. [Cross-dependent graph neural networks for molecular property prediction](https://doi.org/10.1093/bioinformatics/btac039) [\[code\]](https://github.com/uta-smile/CD-MVGNN)
- [JCIM 2022] [HiGNN] Zhu, Weimin, et al. [HiGNN: A Hierarchical Informative Graph Neural Network for Molecular Property Prediction Equipped with Feature-Wise Attention](https://doi.org/10.1021/acs.jcim.2c01099) [\[code\]](https://github.com/idrugLab/hignn)
- [Nat. Commun 2021] Chen, Dong, et al. [Algebraic graph-assisted bidirectional transformers for molecular property prediction](https://doi.org/10.1038/s41467-021-23720-w) [\[code\]](https://github.com/ChenDdon/AGBTcode)

</details>

*Other Related Works*

- [NeurIPS 2020] You, Yuning, et al. [Graph contrastive learning with augmentations](https://proceedings.neurips.cc/paper/2020/hash/3fe230348e9a12c13120749e3f9fa4cd-Abstract.html) [\[code\]](https://github.com/Shen-Lab/GraphCL)
- [ICLR 2020] Hu, Weihua, et al. [Strategies for pre-training graph neural networks](https://arxiv.org/abs/1905.12265) [\[code\]](https://github.com/snap-stanford/pretrain-gnns/)

**Sequence-based methods** <a id="sequence-based-methods"></a>

- [Patterns 2022] [SELFIES] Krenn, Mario, et al. [SELFIES and the future of molecular string representations](https://www.sciencedirect.com/science/article/pii/S2666389922002069) [\[code\]](https://github.com/aspuru-guzik-group/selfies)
- [Nat. Mach. Intell. 2022] [MolFormer] Ross, Jerret, et al. [Large-scale chemical language representations capture molecular structure and properties](https://www.nature.com/articles/s42256-022-00580-7) [\[code\]](https://github.com/IBM/molformer)
- [BCB 2019] [SMILES-BERT] Wang, Sheng, et al. [SMILES-BERT: large scale unsupervised pre-training for molecular property prediction](https://dl.acm.org/doi/abs/10.1145/3307339.3342186) [\[code\]](https://github.com/uta-smile/SMILES-BERT)

<details>
<summary>More papers (1)</summary>

- [Chem. Sci. 2022] [R-SMILES] Zhong, Zipeng, et al. [Root-aligned SMILES: a tight representation for chemical reaction prediction](https://pubs.rsc.org/en/content/articlelanding/2022/sc/d2sc02763a) [\[code\]](https://github.com/otori-bird/retrosynthesis)

</details>


### Mass spectrometry-related properties prediction <a id="ms_prop_prediction"></a>

**Tandem mass spectra prediction** <a id="msms-predicton"></a>

- [Nat. Methods 2026] [ICEBERG] Wang, Runzhong, et al. [Neural spectral prediction for structure annotation with tandem mass spectrometry](https://www.nature.com/articles/s41592-026-03376-4) [\[code\]](https://github.com/coleygroup/ms-pred) [\[website\]](http://iceberg-ms.mit.edu/)
- [NeurIPS 2026] [GLACIER] Wang, Rui-Xi, et al. [GLACIER: Rethinking Mass Spectrum Prediction as an Object Detection Problem](https://arxiv.org/abs/2606.29161) [\[code\]](https://github.com/coleygroup/ms-pred)
- [Anal. Chem. 2026] [ICICLE] Lederbauer, Magdalena, et al. [Fragment-Grounded Neural Simulation of Electron Ionization Mass Spectra at Library Scale](https://doi.org/10.1021/acs.analchem.6c06136) [\[code\]](https://github.com/coleygroup/icicle)
- [Anal. Chem. 2026] [SPHERE-MS] Guan, Yitong, et al. [SPHERE-MS: Hybrid Fragment–Vocabulary Modeling for Accurate and Efficient Tandem Mass Spectra Prediction](https://doi.org/10.1021/acs.analchem.6c01723) [\[code\]](https://github.com/aquilazhang/SPHERE-MS)
- [Nat. Commun 2025] [FIORA] Nowatzky, Yannek, et al. [FIORA: Local neighborhood-based prediction of compound mass spectra from single fragmentation events](https://doi.org/10.1038/s41467-025-57422-4) [\[code\]](https://github.com/BAMeScience/fiora)
- [Nat. Mach. Intell. 2024] Young, Adamo, et al. [Tandem mass spectrum prediction for small molecules using graph transformers](https://arxiv.org/abs/2111.04824) [\[code\]](https://github.com/Roestlab/massformer)
- [Bioinformatics 2024] Li, Xinmeng, et al. [An Ensemble Spectral Prediction (ESP) model for metabolite annotation](https://doi.org/10.1093/bioinformatics/btae490) [\[code\]](https://github.com/xinmengli/ESP)
- [JCIM 2024] Overstreet, Richard E., et al. [QC-GN 2 oMS 2: a Graph Neural Net for High Resolution Mass Spectra Prediction](https://doi.org/10.1021/acs.jcim.4c00446) [\[code\]](https://github.com/PNNL-m-q/qcgnoms)
- [Nat. Commun 2024] Чэн, Бин, et al. [Deep learning prediction of electrospray ionization tandem mass spectra of chemically derived molecules](https://doi.org/10.1038/s41467-024-52805-5) [\[code\]](http://github.com/ADNLab-SCU/DeepCDMs)
- [Anal. Chem. 2024] [PPGB_MS2] Zheng, Fujian, et al. [Predicting Tandem Mass Spectra of Small Molecules Using Graph Embedding of Precursor-Product Ion Pair Graph](https://pubs.acs.org/doi/full/10.1021/acs.analchem.4c04375) [\[code\]](https://github.com/zhengfj1994/PPGB_MS2)
- [Anal. Chem. 2023] Wang, Fei, et al. [Deep Learning-Enabled MS/MS Spectrum Prediction Facilitates Automated Identification Of Novel Psychoactive Substances](https://pubs.acs.org/doi/10.1021/acs.analchem.3c02413) [\[code\]](https://nps-ms.ca/users/sign_in)
- [Nat. Mach. Intell. 2023] Goldman, Samuel, et al. [Annotating metabolite mass spectra with domain-inspired chemical formula transformers](https://www.nature.com/articles/s42256-023-00708-3) [\[code\]](https://github.com/samgoldman97/mist)
- [NeurIPS 2023] Goldman, Samuel, et al. [Prefix-tree decoding for predicting mass spectra from molecules](https://arxiv.org/abs/2303.06470) [\[code\]](https://github.com/samgoldman97/ms-pred)
- [Bioinformatics 2023] Hong, Yuhui, et al. [3DMolMS: prediction of tandem mass spectra from 3D molecular conformations](https://academic.oup.com/bioinformatics/article/39/6/btad354/7186501) [\[code\]](https://github.com/JosieHong/3DMolMS)
- [Anal. Chem. 2023] Zhu, Richard Licheng, et al. [Rapid Approximate Subset-Based Spectra Prediction for Electron Ionization–Mass Spectrometry](https://doi.org/10.1021/acs.analchem.2c02093) [\[code\]](https://github.com/thejonaslab/rassp-public)
- [ICML 2023] Murphy, Michael A., et al. [Efficiently predicting high resolution mass spectra with graph neural networks](https://doi.org/10.48550/arxiv.2301.11419) [\[code\]](https://github.com/murphy17/graff-ms)
- [Anal. Chem. 2021] Wang, Fei, et al. [CFM-ID 4.0: more accurate ESI-MS/MS spectral prediction and compound identification](https://pubs.acs.org/doi/full/10.1021/acs.analchem.1c01465) [\[code\]](https://hub.docker.com/r/wishartlab/cfmid)
- [ACS Cent. Sci. 2019] Wei, Jennifer N., et al. [Rapid prediction of electron–ionization mass spectrometry using neural networks](https://pubs.acs.org/doi/full/10.1021/acscentsci.9b00085) [\[code\]](https://github.com/brain-research/deep-molecular-massspec)

**Retention time prediction** <a id="retention-time-prediction"></a>

- [KDD 2027] [TIMPANI] Hong, Yuhui, and Haixu Tang. [TIMPANI: Target-Informed Pretraining for Retention-Time Prediction across Chromatographic Conditions](https://www.biorxiv.org/content/10.1101/2025.06.26.661631) [\[code\]](https://github.com/josiehong/TIMPANI)
- [Anal. Chem. 2026] [MultiModal-RI] Wang, Xujie, et al. [System-Independent Retention Index Prediction via Multimodal Molecular Representation Learning](https://pubs.acs.org/doi/10.1021/acs.analchem.6c05729)
- [Nat. Methods 2026] Kretschmer, Fleming, et al. [Times are changing but order matters: transferable prediction of small-molecule liquid chromatography retention times](https://www.nature.com/articles/s41592-026-03243-2) [\[website\]](https://2-step.boeckerlab.uni-jena.de/)
- [Anal. Chem. 2025] Stienstra, Cailum M. K., et al. [From Reverse Phase Chromatography to HILIC: Graph Transformers Power Method-Independent Machine Learning of Retention Times](https://doi.org/10.1021/acs.analchem.4c05859) [\[code\]](https://github.com/HopkinsLaboratory/Graphormer-RT)
- [JCIM 2025] Mazraedoost, Sargol, et al. [Prediction of Chromatographic Retention Time of a Small Molecule from SMILES Representation Using a Hybrid Transformer-LSTM Model](https://doi.org/10.1021/acs.jcim.5c00167) [\[code\]](https://github.com/SargolMazraedoost/RT-TR)
- [Anal. Chem. 2025] Li, Yansong, et al. [Prediction of Retention Time by Combining Multiple Data Sets with Chromatographic Parameter Vectorization and Transfer Learning](https://doi.org/10.1021/acs.analchem.5c01703) [\[code\]](https://github.com/DLUT-datas/MDL-TL.git)
- [JCIM 2025] [ABCoRT] Cheng, Guangbin, et al. [ABCoRT: Retention Time Prediction for Metabolite Identification via Atom-Bond Co-Learning](https://doi.org/10.1021/acs.jcim.4c02179) [\[code\]](https://github.com/RiverCCC/ABCoRT)
- [J. Chromatogr. A 2025] Noreldeen, Hamada A. A. [Enhancing lipid identification in LC-HRMS data through machine learning-based retention time prediction](https://doi.org/10.1016/j.chroma.2024.465650) [\[code\]](https://github.com/Hamada-Noreldeen/Enhancing-Lipid-Identification-in-LC-HRMS-Data-Through-Machine-Learning-Based-tR-Prediction)
- [JCIM 2025] Qu, Xinhao, et al. [Prediction of Proteolysis-Targeting Chimeras Retention Time Using XGBoost Model Incorporated with Chromatographic Conditions](https://doi.org/10.1021/acs.jcim.4c01732) [\[code\]](https://github.com/AI-amateur/PROTAC-RT)
- [Bioinformatics 2024] [RT-Transformer] Xue, Jun, et al. [RT-Transformer: Retention time prediction for metabolite annotation to assist in metabolite identification](https://academic.oup.com/bioinformatics/article/40/3/btae084/7613958) [\[code\]](https://github.com/01dadada/RT-Transformer)
- [JCIM 2024] [AIRI] Geer, Lewis Y., et al. [AIRI: Predicting Retention Indices and Their Uncertainties Using Artificial Intelligence](https://doi.org/10.1021/acs.jcim.3c01758) [\[code\]](https://github.com/usnistgov/masskit)
- [J. Cheminform. 2024] Liu, Yuting, et al. [Insights into predicting small molecule retention times in liquid chromatography using deep learning](https://doi.org/10.1186/s13321-024-00905-1) [\[code\]](https://github.com/LiuLime/PredRT_review_2024.git)
- [Anal. Chem. 2023] Kwon, Youngchun, et al. [Retention Time Prediction through Learning from a Small Training Data Set with a Pretrained Graph Neural Network](https://doi.org/10.1021/acs.analchem.3c03177) [\[code\]](https://github.com/seokhokang/retention_time_gnn/)
- [J. Chromatogr. A 2023] [DeepGCN-RT] Kang, Qiyue, et al. [Deep graph convolutional network for small-molecule retention time prediction](https://www.sciencedirect.com/science/article/pii/S0021967323006647) [\[code\]](https://github.com/kangqiyue/DeepGCN-RT)
- [J. Cheminform. 2022] Martínez, Constantino Antonio García, et al. [Probabilistic metabolite annotation using retention time prediction and meta-learned projections](https://doi.org/10.1186/s13321-022-00613-8) [\[code\]](https://github.com/constantino-garcia/cmmrt)
- [Anal. Chem. 2021] [GNN-RT] Yang, Qiong, et al. [Prediction of liquid chromatographic retention time with graph neural networks to assist in small molecule identification](https://pubs.acs.org/doi/full/10.1021/acs.analchem.0c04071) [\[code\]](https://github.com/Qiong-Yang/GNN-RT)
- [J. Chromatogr. A 2021] Fedorova, Elizaveta S., et al. [Deep learning for retention time prediction in reversed-phase liquid chromatography](https://doi.org/10.1016/j.chroma.2021.462792) [\[code\]](https://github.com/Elizachem/SMRT_transfer)
- [Anal. Chem. 2021] Kensert, Alexander, et al. [Graph Convolutional Networks for Improved Prediction and Interpretability of Chromatographic Retention Data](https://doi.org/10.1021/acs.analchem.1c02988) [\[code\]](https://github.com/akensert/GCN-retention-time-predictions)
- [Anal. Chem. 2020] [Retip] Bonini, Paolo, et al. [Retip: retention time prediction for compound annotation in untargeted metabolomics](https://pubs.acs.org/doi/full/10.1021/acs.analchem.9b05765) [\[code\]](https://www.retip.app/)
- [Nat. Commun 2019] Domingo-Almenara, Xavier, et al. [The METLIN small molecule dataset for machine learning-based retention time prediction](https://www.nature.com/articles/s41467-019-13680-7) [\[code\]](https://figshare.com/articles/dataset/The_METLIN_small_molecule_dataset_for_machine_learning-based_retention_time_prediction/8038913)

**Collision cross section prediction** <a id="collision-cross-section-prediction"></a>

- [JCIM 2026] [Deep3DCCS] Wisanpitayakorn, Pattipong, et al. [Deep3DCCS: Geometry-Driven Collision Cross Section Prediction from Multi-View Molecular Projection Tensors](https://doi.org/10.1021/acs.jcim.6c00371) [\[code\]](https://github.com/vivekmathema/Deep3DCCS)
- [Anal. Chem. 2026] [FastCCS] Aghajan, Amir, et al. [FastCCS: A Deep Learning Framework for Accurate Collision Cross-Section Prediction from SMILES with Broad Applications in Cheminformatics and Omics](https://doi.org/10.1021/acs.analchem.5c06101) [\[code\]](https://github.com/AmirAg47/FastCCS)
- [J. Am. Soc. Mass Spectrom. 2026] Ebrahimi, Sadollah, et al. [Supervised Machine Learning and Graph Neural Networks to Predict Collision Cross-Section Values of Aquatic Dissolved Organic Compounds](https://doi.org/10.1021/jasms.5c00276) [\[code\]](https://github.com/ahvan77/ChemMLP-V1.0)
- [Anal. Chem. 2024] de Cripan,  et al. [Predicting the Predicted: A Comparison of Machine Learning-Based Collision Cross-Section Prediction Models for Small Molecules](https://pubs.acs.org/doi/10.1021/acs.analchem.4c00630)
- [Anal. Chem. 2022] [AllCCS2] Zhang, Haosong, et al. [AllCCS2: Curation of Ion Mobility Collision Cross-Section Atlas for Small Molecules Using Comprehensive Molecular Representations](https://pubs.acs.org/doi/full/10.1021/acs.analchem.3c02267) [\[code\]](http://allccs.zhulab.cn/)
- [Anal. Chem. 2022] [CCSP 2.0] Rainey, Markace A., et al. [CCS Predictor 2.0: An open-source jupyter notebook tool for filtering out false positives in metabolomics](https://pubs.acs.org/doi/full/10.1021/acs.analchem.2c03491) [\[code\]](https://github.com/facundof2016/CCSP2.0)
- [J. Am. Soc. Mass Spectrom. 2022] Ross, Dylan H., et al. [High-Throughput Measurement and Machine Learning-Based Prediction of Collision Cross Sections for Drugs and Drug Metabolites](https://doi.org/10.1021/jasms.2c00111) [\[code\]](https://CCSbase.net/dmccs_predictions)
- [Nat. Commun 2020] [AllCCS] Zhou, Zhiwei, et al. [Ion mobility collision cross-section atlas for known and unknown metabolite annotation in untargeted metabolomics](https://www.nature.com/articles/s41467-020-18171-8) [\[code\]](https://github.com/ZhuMetLab/AllCCS)
- [Anal. Chem. 2020] Ross, Dylan H., et al. [Breaking Down Structural Diversity for Comprehensive Prediction of Ion-Neutral Collision Cross Sections](https://doi.org/10.1021/acs.analchem.9b05772) [\[code\]](https://CCSbase.net)
- [Anal. Chem. 2019] [DeepCCS] Plante, Pier-Luc, et al. [Predicting ion mobility collision cross-sections using a deep neural network: DeepCCS](https://pubs.acs.org/doi/full/10.1021/acs.analchem.8b05821) [\[code\]](https://github.com/plpla/DeepCCS/)

**Adduct ion formation prediction** <a id="adduct-prediction"></a>

- [Anal. Chem. 2026] [DeepGCN-FP] Peng, Zehang, et al. [DeepGCN-FP: An Explainable Transfer Learning Approach to Predict Adduct Ion Formation for Enhanced Metabolite Annotation in Spatial Metabolomics](https://doi.org/10.1021/acs.analchem.6c01585) [\[code\]](https://github.com/dadazhetang/DeepGCN-FP)

### Mass spectra representation learning and matching

- [arXiv 2026] [PiFA] Wei, Wentao, et al. [Physics-Informed Fine-Grained Alignment for Structure Elucidation in Mass Spectrometry](https://arxiv.org/abs/2612.14462)
- [NeurIPS 2026] De Waele, Gaetan, et al. [On objective mismatch in molecular retrieval from tandem mass spectrometry](https://arxiv.org/abs/2602.16507) [\[code\]](https://github.com/gdewael/ms-mole)
- [Talanta 2026] [MS2-SMILES AlignNet] Geng, Xuemeng, et al. [MS2-SMILES AlignNet: A cross-modal contrastive learning framework for direct alignment of tandem mass spectra and molecular structures](https://doi.org/10.1016/j.talanta.2026.130121) [\[code\]](https://huggingface.co/monaaaaaaa/MS2-SMILES-AlignNet)
- [Brief. Bioinform. 2026] [LipiDetective] Würf, Vivian, et al. [LipiDetective: a deep learning model for the identification of molecular lipid species in tandem mass spectra](https://doi.org/10.1093/bib/bbag378) [\[code\]](https://github.com/LipiTUM/lipidetective)
- [JCIM 2026] Rakhshaninejad, Morteza, et al. [Reliable Molecular Retrieval from Mass Spectra Using Conformal Prediction](https://doi.org/10.1021/acs.jcim.6c00727) [\[code\]](https://github.com/moranej/ms-cp)
- [Talanta 2026] Zhang, Xiaofeng, et al. [A novel Transformer-MLP fusion network for metabolite identification from mass spectra](https://doi.org/10.1016/j.talanta.2025.129123) [\[code\]](https://github.com/snow0726/FFNet)
- [Anal. Chem. 2026] Zhou Chen, Yan, et al. [Learning from All Views: A Multiview Contrastive Framework for Metabolite Annotation](https://doi.org/10.1021/acs.analchem.5c05675) [\[code\]](https://github.com/HassounLab/MVP)
- [Nat. Commun 2026] de Jonge, Niek F., et al. [Cross ionization mode chemical similarity prediction between tandem mass spectra in metabolomics](https://doi.org/10.1038/s41467-026-69083-y) [\[code\]](https://github.com/matchms/ms2deepscore)
- [Nat. Biotechnol. 2025] [DreaMS] Bushuiev, Roman, et al. [Self-supervised learning of molecular representations from millions of tandem mass spectra using DreaMS](https://www.nature.com/articles/s41587-025-02663-3) [\[code\]](https://github.com/pluskal-lab/DreaMS)
- [Anal. Chem. 2025] [CSU-MS2] Xie, Ting, et al. [CSU-MS2: A Contrastive Learning Framework for Cross-Modal Compound Identification from MS/MS Spectra to Molecular Structures](https://doi.org/10.1021/acs.analchem.5c01594) [\[code\]](https://github.com/tingxiecsu/CSU-MS2)
- [Anal. Chem. 2025] Xiong, Peng, et al. [Supervised Contrastive Learning Leads to More Reasonable Spectral Embeddings](https://doi.org/10.1021/acs.analchem.5c02655) [\[code\]](https://github.com/sword-nan/SpecEmbedding)
- [Anal. Chem. 2024] [MSBERT] Zhang, Hailing, et al. [MSBERT: Embedding Tandem Mass Spectra into Chemically Rational Space by Mask Learning and Contrastive Learning](https://pubs.acs.org/doi/10.1021/acs.analchem.4c02426) [\[code\]](https://github.com/zhanghailiangcsu/MSBERT)
- [Nat. Commun 2024] [METASPACE-ML] Wadie, Bishoy, et al. [METASPACE-ML: Context-specific metabolite annotation for imaging mass spectrometry using machine learning](https://doi.org/10.1038/s41467-024-52213-9) [\[code\]](https://github.com/metaspace2020/metaspace)
- [Anal. Chem. 2024] [CMSSP] Chen, Lu, et al. [CMSSP: A Contrastive Mass Spectra-Structure Pretraining Model for Metabolite Identification](https://doi.org/10.1021/acs.analchem.4c03724) [\[code\]](https://huggingface.co/OliXio/CMSSP)
- [J. Cheminform. 2024] [IDSL_MINT] Baygi, Sadjad Fakouri, et al. [IDSL_MINT: a deep learning framework to predict molecular fingerprints from mass spectra](https://doi.org/10.1186/s13321-024-00804-5) [\[code\]](https://github.com/idslme/IDSL_MINT)
- [Anal. Chem. 2023] [CLERMS] Guo, Hao, et al. [Contrastive learning-based embedder for the representation of tandem mass spectra](https://pubs.acs.org/doi/abs/10.1021/acs.analchem.3c00260) [\[code\]](https://github.com/HaldamirS/CLERMS)
- [Nat. Commun 2023] [FastEI] Yang, Qiong, et al. [Ultra-fast and accurate electron ionization mass spectrum matching for compound identification with million-scale in-silico library](https://www.nature.com/articles/s41467-023-39279-7) [\[code\]](https://github.com/Qiong-Yang/FastEI)
- [Nat. Commun 2023] Pena, Aivett Bilbao, et al. [PeakDecoder enables machine learning-based metabolite annotation and accurate profiling in multidimensional mass spectrometry measurements](https://doi.org/10.1038/s41467-023-37031-9) [\[code\]](https://github.com/EMSL-Computing/PeakDecoder)
- [Nat. Mach. Intell. 2022] Bach, Eric, et al. [Joint structural annotation of small molecules using liquid chromatography retention order and tandem mass spectrometry data](https://doi.org/10.1038/s42256-022-00577-2) [\[code\]](https://github.com/aalto-ics-kepaco/lcms2struct_exp)
- [J. Cheminform. 2022] Ljoncheva, Milka, et al. [Machine learning for identification of silylated derivatives from mass spectra](https://doi.org/10.1186/s13321-022-00636-1) [\[code\]](https://github.com/aalto-ics-kepaco/PPIprediction-w-IOKR-MKL)
- [PLoS Comput. Biol. 2021] Huber, Florian, et al. [Spec2Vec: Improved mass spectral similarity scoring through learning of structural relationships](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008724) [\[code\]](https://github.com/iomega/spec2vec) 
- [J. Cheminform. 2021] Huber, Florian, et al. [MS2DeepScore: a novel deep learning similarity measure to compare tandem mass spectra](https://jcheminf.biomedcentral.com/articles/10.1186/s13321-021-00558-4) [\[code\]](https://github.com/matchms/ms2deepscore)
- [J. Chromatogr. A 2021] Bendik, Joseph J., et al. [Automated high confidence compound identification of electron ionization mass spectra for nontargeted analysis](https://doi.org/10.1016/j.chroma.2021.462656) [\[code\]](https://github.com/sharmaricha200/thesis.git)
- [Anal. Chem. 2020] Matyushin, Dmitriy D., et al. [Deep Learning Driven GC-MS Library Search and Its Application for Metabolomics](https://doi.org/10.1021/acs.analchem.0c02082) [\[code\]](https://www.doi.org/10.6084/m9.figshare.12685790)
- [Anal. Chem. 2019] [DeepMASS] Ji, Hongchao, et al. [Deep MS/MS-aided structural-similarity scoring for unknown metabolite identification](https://pubs.acs.org/doi/10.1021/acs.analchem.8b05405) [\[code\]](https://github.com/hcji/DeepMASS)

### Mass spectra peak annotation/assignment

- [Brief. Bioinform. 2025] [SingleFrag] Pérez-Ribera, Maribel, et al. [SingleFrag: a deep learning tool for MS/MS fragment and spectral prediction and metabolite annotation](https://doi.org/10.1093/bib/bbaf333) [\[code\]](https://github.com/MaribelPR/SingleFrag)
- [J. Cheminform. 2025] [mineMS2] Delabrière, Alexis, et al. [mineMS2: annotation of spectral libraries with exact fragmentation patterns](https://doi.org/10.1186/s13321-025-01051-y) [\[code\]](https://github.com/adelabriere/mineMS2)
- [Anal. Chem. 2022] Graça, Gonçalo, et al. [Automated Annotation of Untargeted All-Ion Fragmentation LC–MS Metabolomics Data with MetaboAnnotatoR](https://doi.org/10.1021/acs.analchem.1c03032) [\[code\]](https://github.com/gggraca/MetaboAnnotatoR)
- [J. Cheminform. 2016] Ruttkies, Christoph, et al. [MetFrag relaunched: incorporating strategies beyond in silico fragmentation](https://link.springer.com/article/10.1186/S13321-016-0115-9) [\[website\]](https://ipb-halle.github.io/MetFrag/)
- [Nucleic Acids Res. 2014] Allen, Felicity, et al. [CFM-ID: a web server for annotation, spectrum prediction and metabolite identification from tandem mass spectra](https://academic.oup.com/nar/article/42/W1/W94/2437594) [\[website\]](https://cfmid.wishartlab.com/) *CFM-ID is designed for three tasks: spectrum prediction, peak assignment, and compound identification.*
- [Anal. Chem. 2014] Ma, Yan, et al. [MS2Analyzer: A software for small molecule substructure annotations from accurate tandem mass spectra](https://pubs.acs.org/doi/full/10.1021/ac502818e) [\[website\]](https://fiehnlab.ucdavis.edu/projects/MS2Analyzer/)

### Chemical formula prediction from mass spectra

- [Nat. Commun 2025] [FIDDLE] Hong, Yuhui, et al. [FIDDLE: a deep learning method for chemical formulas prediction from tandem mass spectra](https://www.nature.com/articles/s41467-025-66060-9) [\[code\]](https://github.com/josiehong/FIDDLE)
- [Nat. Commun 2025] [MetDNA3] Zhang, Haosong, et al. [Knowledge and data-driven two-layer networking for accurate metabolite annotation in untargeted metabolomics](https://www.nature.com/articles/s41467-025-63536-6) [\[code\]](https://github.com/ZhuMetLab/MrnAnnoAlgo3) 
- [Anal. Chem. 2025] [SMART] Cao, Yinghao, et al. [SMART: An Approach for Accurate Formula Assignment in Spatially Resolved Metabolomics](https://doi.org/10.1021/acs.analchem.4c06210) [\[code\]](https://github.com/bioinfo-ibms-pumc/SMART)
- [Anal. Chem. 2025] [CRB-FCC] Wang, Ren‐Qi, et al. [CRB-FCC: A Standardized Nontargeted Analysis for Formula Assignment and Structure Annotation](https://doi.org/10.1021/acs.analchem.5c03451) [\[code\]](https://github.com/iconSS/FCC)
- [JCIM 2023] Goldman, Samuel, et al. [MIST-CF: Chemical formula inference from tandem mass spectra](https://pubs.acs.org/doi/full/10.1021/acs.jcim.3c01082) [\[code\]](https://github.com/samgoldman97/mist-cf)
- [Nat. Methods 2023] [BUDDY] Xing, Shipei, et al. [BUDDY: molecular formula discovery via bottom-up MS/MS interrogation](https://www.nature.com/articles/s41592-023-01850-x) [\[code1\]](https://github.com/Philipbear/msbuddy) [\[code2\]](https://github.com/Philipbear/BUDDY_Metabolomics) 
- [Anal. Chem. 2022] Baygi, Sadjad Fakouri, et al. [IDSL.UFA Assigns High-Confidence Molecular Formula Annotations for Untargeted LC/HRMS Data Sets in Metabolomics and Exposomics](https://doi.org/10.1021/acs.analchem.2c00563) [\[code\]](https://github.com/idslme/IDSL.UFA)
- [Nat. Methods 2021] [HERMES] Giné, Roger, et al. [HERMES: a molecular-formula-oriented method to target the metabolome](https://doi.org/10.1038/s41592-021-01307-z) [\[code\]](https://github.com/RogerGinBer/RHermes)
- [J. Cheminform. 2021] Guillevic, Myriam, et al. [Automated fragment formula annotation for electron ionisation, high resolution mass spectrometry: application to atmospheric measurements of halocarbons](https://doi.org/10.1186/s13321-021-00544-w) [\[code\]](https://gitlab.inria.fr/guillevi/alpinac/)
- [Nat. Mach. Intell. 2020] Ludwig, Marcus, et al. [Database-independent molecular formula annotation using Gibbs sampling through ZODIAC](https://doi.org/10.1038/s42256-020-00234-6) [\[code\]](https://github.com/sirius-ms/sirius)
- [Anal. Chem. 2020] [CycloBranch 2] Novák, Jiří, et al. [CycloBranch 2: Molecular Formula Annotations Applied to imzML Data Sets in Bimodal Fusion and LC-MS Data Files](https://doi.org/10.1021/acs.analchem.0c00170) [\[code\]](https://github.com/novak-jiri/cyclobranch)
- [Nat. Methods 2019] [SIRIUS 4] Dührkop, Kai, et al. [SIRIUS 4: a rapid tool for turning tandem mass spectra into metabolite structure information](https://www.nature.com/articles/s41592-019-0344-8) [\[code\]](https://github.com/boecker-lab/sirius)

### De novo molecular structure elucidation from MS/MS spectra <a id="de-novo-molecular-structure-elucidation-from-msms-spectra"></a>

- [arXiv 2026] [SOUR] Liu, Hongxuan, et al. [SOUR: Scaling Synthetic Data for Small Molecule Structure Elucidation via Train- and Test-Time Guidance](https://arxiv.org/abs/2612.12176) [\[code\]](https://github.com/coleygroup/SOUR)
- [JACS Au 2026] [MS2Forge] Hua, Qiyao, et al. [MS2Forge: Bayesian Flow Network for De Novo Molecular Structure Generation from Tandem Mass Spectra](https://pubs.acs.org/doi/10.1021/jacsau.6c01423) [\[code\]](https://github.com/huaqiyao/MS2forge)
- [arXiv 2026] [GEMS] Acikalin, Utku Umur, et al. [GEMS: Molecular Structure Elucidation as Learned Search over Isomer Graphs](https://arxiv.org/abs/2610.23617)
- [ICLR 2026] [FlowMS] Nie, Jianan, et al. [FlowMS: Flow Matching for De Novo Structure Elucidation from Mass Spectra](https://arxiv.org/abs/2603.18397)
- [Nat. Commun 2026] Wang, Hongmiao, et al. [Structure-informed deep generation enables de novo metabolite annotation in untargeted metabolomics](https://doi.org/10.1038/s41467-026-72149-6) [\[code\]](https://github.com/ZhuMetLab/MetGenX)
- [NeurIPS 2025] [MS-BART] Han, Yang, et al. [MS-BART: Unified Modeling of Mass Spectra and Molecules for Structure Elucidation](https://arxiv.org/abs/2510.20615) [\[code\]](https://github.com/OpenDFM/MS-BART)
- [ICML 2025] [DiffMS] Bohde, Marshall, et al. [DiffMS: Diffusion Generation of Molecules Conditioned on Mass Spectra](https://proceedings.mlr.press/v267/bohde25a.html) [\[code\]](https://github.com/coleygroup/DiffMS)
- [Anal. Chem. 2025] Martin, Margaret R., et al. [Optimized De Novo Molecular Generation (OMG) for Mass Spectra Annotation Using Transfer and Reinforcement Learning](https://doi.org/10.1021/acs.analchem.5c01770) [\[code\]](https://github.com/HassounLab/OMG)
- [Anal. Chem. 2025] Zong, Guohao, et al. [A Spectrum-to-Structure Diffusion Model for De Novo Small Molecule Generation](https://doi.org/10.1021/acs.analchem.5c05374) [\[code\]](https://github.com/GaoHoufu/DiffNovo)
- [Nat. Methods 2022] [MSNovelist] Stravs, Michael A., et al. [MSNovelist: de novo structure generation from mass spectra](https://www.nature.com/articles/s41592-022-01486-3) [\[code\]](https://github.com/meowcat/MSNovelist)
- [Bioinformatics 2022] Dührkop, Kai. [Deep kernel learning improves molecular fingerprint prediction from tandem mass spectra](https://doi.org/10.1093/bioinformatics/btac260) [\[code\]](https://bio.informatik.uni-jena.de/software/sirius)

## Machine learning in small molecules chromatography

> Mass spectrometry is often coupled with chromatographic techniques, such as GC-MS (gas chromatography-mass spectrometry) or LC-MS (liquid chromatography-mass spectrometry). In these combined techniques, the chromatographic method separates the compounds, and then the mass spectrometer analyzes each separated compound for identification and quantification.

- [Nat. Commun 2025] Xu, Hao Jun, et al. [Explicit relation between thin film chromatography and column chromatography conditions from statistics and machine learning](https://doi.org/10.1038/s41467-025-56136-x) [\[code\]](https://github.com/woshixuhao/Discovery_of_column_chromatography/tree/main/data)
- [Anal. Chem. 2024] [3DMolCSP] Hong, Yuhui, et al. [Enhanced Structure-Based Prediction of Chiral Stationary Phases for Chromatographic Enantioseparation from 3D Molecular Conformations](https://pubs.acs.org/doi/full/10.1021/acs.analchem.3c04028) [\[code\]](https://github.com/JosieHong/3DMolCSP)
- [Nat. Commun 2023] [QGeoGNN] Xu, Hao, et al. [Retention time prediction for chromatographic enantioseparation by quantile geometry-enhanced graph neural network](https://www.nature.com/articles/s41467-023-38853-3) [\[code\]](https://github.com/woshixuhao/Retention-Time-Prediction-for-Chromatographic-Enantioseparation/tree/main/code)
- [J. Sep. Sci. 2018] Piras, Patrick, et al. [Modeling and predicting chiral stationary phase enantioselectivity: An efficient random forest classifier using an optimally balanced training dataset and an aggregation strategy](https://analyticalsciencejournals.onlinelibrary.wiley.com/doi/full/10.1002/jssc.201701334)
- [J. Chromatogr. A 2016] Sheridan, Robert, et al. [Toward structure-based predictive tools for the selection of chiral stationary phases for the chromatographic separation of enantiomers](https://www.sciencedirect.com/science/article/pii/S0021967316306732) 

## Related awesome lists

- [Awesome Mass Spectra Libraries](https://github.com/merlin-ms/awesome-mass-spectral-libraries): mass spectral libraries and related properties.
- [Awesome Small Molecule Machine Learning](https://github.com/benb111/awesome-small-molecule-ml): machine learning for small molecules.
- [Awesome Cheminformatics](https://github.com/hsiaoyi0504/awesome-cheminformatics): computational methods in chemistry.
- [Awesome Python Chemistry](https://github.com/lmmentel/awesome-python-chemistry): Python frameworks, libraries and resources for chemistry.
- [Awesome DeepBio](https://github.com/gokceneraslan/awesome-deepbio) & [deeplearning-biology](https://github.com/hussius/deeplearning-biology): deep learning in biology.
- [awesome-pretrain-on-molecules](https://github.com/junxia97/awesome-pretrain-on-molecules): pre-training on molecules.
