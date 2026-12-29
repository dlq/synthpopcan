SynthPopCan Documentation
=========================

SynthPopCan is maintained research software for Canadian synthetic population
work: control tables, iterative proportional fitting, Statistics Canada source
inspection, census microdata adapters, linked household/person tree models, and
validation reports. Version 1.0 stabilizes the documented interfaces; that
stability does not turn bounded statistical evidence into a universal fitness,
privacy, or representativeness claim.

Most SynthPopCan workflows have the same basic shape. We begin by **inspecting
sources** and deciding which categories, geographies, and constraints are
relevant to the research question. We then **prepare inputs** such as controls,
seed rows, or model packages; **generate outputs** such as weights or linked
household/person rows; **validate the result** against controls and linkage
rules; and **keep the evidence** with the output. The final CSV is only part of
the work: the source notes, category mappings, commands, random seeds, and
validation reports are what make the generated population interpretable.

.. note::

   The ``latest`` documentation follows the development branch and may include
   work planned for the next release. Use ``stable`` for the latest tagged
   version. The :doc:`Installation <installation>` page explains package and
   source-checkout installation paths.

Start By Task
-------------

If we are new to SynthPopCan, follow these pages in order:

#. Read the :doc:`Introduction <introduction>` to understand what synthetic
   populations are and what SynthPopCan can and cannot claim.
#. Use :doc:`Installation <installation>` to install the package and run a
   small fictional smoke test.
#. Continue to :doc:`Getting Started <getting-started>` to choose a workflow
   and move into the **web app**, **command-line tools**, or **notebook API**.
#. Follow the bilingual :doc:`Quebec 2021 case study
   <case-study-quebec-2021>` for a complete, checksummed model workflow in
   English and French.

If SynthPopCan is already installed, we can go directly to
:doc:`Getting Started <getting-started>`.

Most new readers should start with one of these generation workflows:

**IPF from margin tables**
   Use this when we have seed rows and public control totals, or when we want
   to find a Statistics Canada WDS table and turn it into IPF inputs. The
   local :doc:`web app <web-app>` provides forms, previews, and downloads. For
   scripts and methods sections, use :doc:`Statistics Canada Sources <statcan>`,
   :doc:`Controls <controls>`, and :doc:`IPF <ipf>`.

**Generate from existing model**
   Use this when we have a prepared household/person model package and want to
   generate linked synthetic households and people. Start a durable Python-backed
   run in the :doc:`web app <web-app>`, or use
   :doc:`Generate From a Model Package <tree-generate>` when we need
   command-line details. :doc:`Tree Models <tree>` is the advanced path for
   training, auditing, and packaging a new model.

**Assign linked output to small areas**
   Use this after generating candidate household/person rows when we also have
   small-area Census Profile controls. Start with
   :doc:`Small-Area Linked Synthesis <small-area>` for the current
   household-first workflow.

**Attach external context as sidecar layers**
   Use :doc:`External-Data Enrichment <enrichment>` after generating a linked
   population when a research question needs geography, environment, service,
   facility, or other governed external context.

**Hand a population to another research tool**
   Use :doc:`Portable Population Exchange <exchange>` to package linked CSVs,
   relationships, a data dictionary, provenance, hashes, and validation as a
   simulator-neutral population contribution.

If we want to work in a notebook or teaching script, start with
:doc:`Getting Started With the Beginner API <library-getting-started>`. That
page uses ``import synthpopcan as spc`` and keeps **advanced training**,
**auditing**, and **packaging** out of the first path.

If we prefer the command line but want the same beginner lane as the web app,
start with :doc:`Command-Line Getting Started <command-line>`. Its built-in
workflow guides can also remind us of the next command:

.. code-block:: bash

   synthpopcan guide ipf
   synthpopcan guide model
   synthpopcan guide small-area

Advanced source preparation, microdata adapters, model training, audit reports,
and release-readiness checks are still documented, but they come after the
beginner generation workflows.

.. toctree::
   :maxdepth: 2
   :caption: Overview

   introduction
   installation
   getting-started
   field-primer
   glossary
   acknowledgments

.. toctree::
   :maxdepth: 2
   :caption: Guided Interfaces

   case-study-quebec-2021
   web-app
   command-line
   library-getting-started

.. toctree::
   :maxdepth: 2
   :caption: Core Workflows

   data
   statcan
   controls
   ipf
   tree-generate
   small-area
   validate

.. toctree::
   :maxdepth: 2
   :caption: Advanced Data and Models

   microdata
   tree
   tree-model-development
   linked-population
   geodata
   enrichment
   exchange

.. toctree::
   :maxdepth: 2
   :caption: Methods, Evidence, and Policy

   field-eligibility
   small-area-control-coverage
   methodological-validation
   compatibility
   correctness
   stewardship

.. toctree::
   :maxdepth: 2
   :caption: Library Reference

   library
   library-recipes
   api

.. toctree::
   :hidden:

   small-area-reference
   records/readiness-2026-10-22
   records/localization-role-review-2026-11-14
   records/core-web-localization-baseline-2026-11-21
   records/web-dynamic-message-review-2026-11-22
   records/web-french-audit-2026-12-29
   records/dependency-review-2026-12-29
   records/optional-performance-2026-12-29
   records/scipy-support-2026-12-29
   records/dependency-tooling-2026-12-29
   records/bilingual-profile-source-review-2026-11-21
   records/mother-tongue-source-review-2026-11-22
   records/municipal-validation-2026-12-29
   records/western-housing-and-composition-2026-12-29
   records/prairie-validation-2026-12-29
   records/prairie-owner-support-2026-12-29
   records/prairie-reuse-and-language-2026-12-29
   records/fresh-municipal-exchanges-2026-12-29
   records/matched-duplicate-removal-2026-12-29
   records/atlantic-owner-support-2026-12-29
   records/mother-tongue-decision-2026-12-29
   records/home-language-source-review-2026-12-29
   records/place-of-birth-source-review-2026-12-29
   records/income-bands-source-review-2026-12-29
   records/archive-transition-review-2026-11-14
   records/typing-ratchet-2026-11-14
   web-localization-contract
   records/correctness-refactor-2026-10-22
   records/python-3.15-review-2026-11-20
   records/python-3.15-lock-review-2026-11-21
   records/python-3.15-linux-acceptance-2026-11-22
   records/python-3.15-platform-decision-2026-11-22
