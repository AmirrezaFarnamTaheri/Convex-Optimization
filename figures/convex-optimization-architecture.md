---
id: architecture
type: architecture-design
title: Source and runtime architecture
parent: course-goal
status: draft
depends-on:
  - design-contract
tags:
  - architecture
  - static-site
  - verification
---
# Convex Optimization Lite — Source and Runtime Architecture

The architecture is static-first. Lecture HTML is the canonical curriculum; widgets extend it but do not own the theory. Generated figures and navigation indices have explicit source scripts, so the repository does not depend on hand-maintained binary or metadata copies.

```mermaid
flowchart LR
    classDef content fill:#eef5ff,stroke:#4066b0,color:#17223b,stroke-width:1.5px;
    classDef runtime fill:#f3f0ff,stroke:#7656a8,color:#241b36,stroke-width:1.5px;
    classDef generated fill:#eef9f2,stroke:#43845a,color:#17311f,stroke-width:1.5px;
    classDef quality fill:#fff7e7,stroke:#a56c1c,color:#3c2a10,stroke-width:1.5px;
    classDef optional fill:#f5f5f5,stroke:#737373,color:#242424,stroke-dasharray:4 3;

    subgraph LEARN["Learning surfaces"]
        HOME["index.html\ncourse map"]:::content
        SYL["syllabus.html\n17-lecture sequence"]:::content
        LEC["topics/00…16/index.html\ncanonical lecture content"]:::content
        PROOFS["proofs.html\n35-proof compendium"]:::content
        ADV["advanced-topics.html\n24-topic supplement"]:::content
        PBANK["problem-bank.html\n220 solved exercises"]:::content
        CASES["case-studies.html\n5 case studies"]:::content
    end

    subgraph INTERACT["Interactive runtime"]
        WIDGETS["topics/*/widgets/js\nD3 / Three / numerical widgets"]:::runtime
        D3["static/lib/d3\nlocal ESM bridge + bundle"]:::runtime
        THREE["static/lib/three\nThree module + OrbitControls"]:::runtime
        PYMGR["static/js/pyodide-manager.js\nshared runtime + package cache"]:::runtime
        PYFULL["full Pyodide runtime\noptional offline materialization"]:::optional
    end

    subgraph SOURCE["Generated content sources"]
        FIGSRC["tools/generate_figures.py\n+ data/generated-figures.json"]:::generated
        SVG["static/assets/generated/*.svg"]:::generated
        IDX["tools/build_indices.py\nproblems + diagrams metadata"]:::generated
        PGEN["tools/build_problem_bank.py"]:::generated
        META["data/problems-index.json\ndata/diagrams-index.json"]:::generated
        AUDITJSON["data/curriculum-audit.json"]:::generated
    end

    subgraph QA["Deterministic verification"]
        SITE["verify_site.py\nfiles + fragment anchors"]:::quality
        CURR["tools/audit_curriculum.py\n17 lectures / 0 notebooks"]:::quality
        MOD["tools/verify_modules.py\nES-module resolution"]:::quality
        EPY["tools/verify_embedded_python.py\nPyodide source compile"]:::quality
        ANCH["tools/normalize_exercise_anchors.py"]:::quality
        NUM["tools/verify_numerical_invariants.py\nmathematical regression checks"]:::quality
    end

    HOME --> LEC
    SYL --> LEC
    SYL --> PROOFS
    SYL --> PBANK
    SYL --> ADV
    SYL --> CASES
    PBANK --> LEC
    LEC --> WIDGETS
    WIDGETS --> D3
    WIDGETS --> THREE
    WIDGETS --> PYMGR
    PYMGR -. "fallback or offline" .-> PYFULL

    FIGSRC --> SVG
    SVG --> LEC
    IDX --> META
    META --> PGEN
    PGEN --> PBANK
    CURR --> AUDITJSON

    SITE -. verifies .-> LEARN
    SITE -. verifies .-> SVG
    MOD -. verifies .-> WIDGETS
    EPY -. verifies .-> WIDGETS
    NUM -. verifies .-> WIDGETS
    ANCH -. normalizes .-> LEC
    CURR -. audits .-> LEC
```

## Control/data flow

1. `index.html` and `syllabus.html` route students into the 17 lecture pages and the proof, problem-bank, case-study, and advanced reference surfaces.
2. Lecture pages load local D3/Three modules and, only when needed, the shared Pyodide manager.
3. The Pyodide manager caches one runtime and requested packages; a complete offline runtime is optional rather than bundled into the Lite source archive.
4. `tools/generate_figures.py` owns generated SVG diagrams, while `tools/build_indices.py` owns problem/diagram metadata.
5. `tools/build_problem_bank.py` renders the practice index from `data/problems-index.json`, preventing a second manually maintained exercise catalogue.
6. Verification is layered: site/anchor integrity, curriculum census, ES-module resolution, embedded-Python compilation, numerical invariant tests, and generated-output drift checks.

## Verification boundary

The diagram distinguishes deterministic source verification from browser execution. A real browser remains responsible for layout, pointer/touch behavior, WebGL rendering, and runtime package execution; those properties are not inferred from static checks.
