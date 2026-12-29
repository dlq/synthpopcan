export function buildIpfRequest({
  uploads,
  weightColumn,
  maxIterations,
  tolerance,
  allowNonconverged,
}) {
  return {
    workflow: "ipf",
    inputs: {
      seed_upload_id: uploads.seed.upload_id,
      controls_upload_id: uploads.controls.upload_id,
    },
    options: {
      weight_column: weightColumn || null,
      max_iterations: maxIterations,
      tolerance,
      allow_nonconverged: allowNonconverged,
    },
  };
}

export function buildModelOptions({ households, conditions, randomSeed }) {
  return {
    households,
    conditions: parseConditions(conditions),
    random_seed: randomSeed,
    chunk_size: 1000,
  };
}

export function buildModelRequest(inputs, options) {
  return { workflow: "model", inputs, options };
}

export class ModelConditionError extends Error {}

export function parseConditions(value) {
  const conditions = {};
  for (const item of value.split(",")) {
    if (!item.trim()) continue;
    const separator = item.indexOf("=");
    if (separator < 1)
      throw new ModelConditionError("Conditions must use name=value pairs.");
    conditions[item.slice(0, separator).trim()] = item.slice(separator + 1).trim();
  }
  return conditions;
}

// Only application-authored values carry a message ID. A source label such
// as "None" or "Recorded" must stay intact, even after switching languages.
function workspaceCapacity(estimate) {
  return estimate.enough_disk
    ? ["Workspace capacity", "Enough disk space", "web.ipfui.m061"]
    : ["Workspace capacity", "Insufficient disk space", "web.ipfui.m062"];
}

function yesNo(label, value) {
  return value ? [label, "Yes", "web.ipfui.m064"] : [label, "No", "web.ipfui.m065"];
}

export function ipfPreflightView(preflight) {
  const diagnostics = preflight.input_diagnostics;
  const estimate = preflight.estimate;
  return {
    items: [
      ["Seed records", diagnostics.seed_records],
      ["Control margins", diagnostics.control_margins],
      [
        "Dimensions",
        diagnostics.dimensions?.map((item) => item.dimension).join(", ") || "—",
      ],
      ["Compact output rows", estimate.compact_output_rows],
      ["Fitted population total", estimate.population_total],
      ["Estimated artifact size", formatBytes(estimate.output_bytes)],
      workspaceCapacity(estimate),
    ],
    problems: [
      ...diagnostics.dimensions
        .filter((item) => item.status !== "ok")
        .map((item) => item.detail),
      ...diagnostics.unsupported_cells.map(
        (item) => item.detail ?? "A control cell has no matching seed support.",
      ),
    ],
  };
}

/** Present known structured IPF checks without interpreting source labels as text. */
export function presentIpfProblems(diagnostics, translate) {
  const messages = [];
  for (const check of diagnostics.dimensions) {
    if (check.status === "ok") continue;
    const dimension = check.dimension;
    if (
      check.status === "problem" &&
      typeof dimension === "string" &&
      check.seed_column === "missing"
    ) {
      messages.push(translate("web.ipf.diagnostic.column", { dimension }));
      continue;
    }
    if (
      check.status === "problem" &&
      typeof dimension === "string" &&
      check.seed_column === "found" &&
      Array.isArray(check.missing_categories) &&
      Array.isArray(check.unused_seed_categories) &&
      check.missing_categories.every((item) => typeof item === "string") &&
      check.unused_seed_categories.every((item) => typeof item === "string")
    ) {
      if (check.missing_categories.length)
        messages.push(
          translate("web.ipf.diagnostic.missing", {
            dimension,
            categories: check.missing_categories.join(", "),
          }),
        );
      if (check.unused_seed_categories.length)
        messages.push(
          translate("web.ipf.diagnostic.unused", {
            dimension,
            categories: check.unused_seed_categories.join(", "),
          }),
        );
      if (check.missing_categories.length || check.unused_seed_categories.length)
        continue;
    }
    messages.push(
      translate("web.ipf.diagnostic.unknown", { detail: String(check.detail ?? "") }),
    );
  }
  for (const cell of diagnostics.unsupported_cells) {
    const categories = cell.categories;
    if (
      typeof cell.margin === "string" &&
      Array.isArray(cell.dimensions) &&
      cell.dimensions.every((dimension) => typeof dimension === "string") &&
      typeof cell.target === "number" &&
      Number.isFinite(cell.target) &&
      cell.target > 0 &&
      categories &&
      typeof categories === "object" &&
      !Array.isArray(categories) &&
      Object.values(categories).every((value) => typeof value === "string") &&
      cell.dimensions.length === Object.keys(categories).length &&
      cell.dimensions.every((dimension) => Object.hasOwn(categories, dimension))
    ) {
      messages.push(
        translate("web.ipf.diagnostic.cell", {
          margin: cell.margin,
          categories: Object.entries(categories)
            .map(([key, value]) => `${key}=${value}`)
            .join(", "),
        }),
      );
    } else {
      messages.push(
        translate("web.ipf.diagnostic.unknown", {
          detail: String(cell.detail ?? "A control cell has no matching seed support."),
        }),
      );
    }
  }
  return messages;
}

export function modelPreflightItems(preflight) {
  const model = preflight.model_diagnostics;
  const { review_status, safe_demo, publishable_candidate } = model.privacy;
  return [
    ["Package", model.name],
    yesNo("Publishable candidate", publishable_candidate),
    review_status
      ? ["Privacy review", review_status]
      : safe_demo
        ? ["Privacy review", "Safe synthetic demo", "web.modelui.safedemo"]
        : ["Privacy review", "Recorded", "web.modelui.recorded"],
    model.conditions.length
      ? ["Supported conditions", model.conditions.join(", ")]
      : ["Supported conditions", "None", "web.modelui.noconditions"],
    ["Requested households", preflight.estimate.households],
    ["Planning storage allowance", formatBytes(preflight.estimate.output_bytes)],
    ["Storage estimate basis", preflight.estimate.storage_basis],
    workspaceCapacity(preflight.estimate),
  ];
}

export function runResultView(run) {
  if (run.workflow === "model") {
    return {
      intro:
        "Linked household and person artifacts were generated and validated in Python.",
      previewHeading: "Household output preview",
      secondaryPreviewHeading: "Person output preview",
      showSecondaryPreview: true,
      diagnostics: [
        ["Generated households", run.summary.generated_households],
        ["Generated persons", run.summary.generated_persons],
        run.summary.linked_validation_passed
          ? ["Linked validation", "Passed", "web.modelui.m029"]
          : ["Linked validation", "Failed", "web.modelui.m030"],
        run.summary.package?.name
          ? ["Package", run.summary.package.name]
          : ["Package", "Prepared linked model", "web.modelui.m031"],
      ],
      previews: [
        ["primary", "households"],
        ["secondary", "persons"],
      ],
      warning: null,
    };
  }
  if (run.workflow === "small_area") {
    return {
      intro: "Linked candidates were generated, calibrated, and validated in Python.",
      previewHeading: "Assigned household preview",
      secondaryPreviewHeading: "Assigned person preview",
      showSecondaryPreview: true,
      diagnostics: [
        ["Assigned households", run.summary.assigned_households],
        ["Assigned persons", run.summary.assigned_persons],
        ["Target geographies", run.summary.total_geographies],
        ["Non-converged geographies", run.summary.non_converged_count],
        ["Maximum absolute error", run.summary.max_abs_error],
        describeResidual(run.summary.largest_residuals?.[0]),
        run.summary.realized_max_abs_error == null
          ? ["Realized maximum error", "Not reported", "web.smallarea.dynamic027"]
          : ["Realized maximum error", run.summary.realized_max_abs_error],
        ["Calibration mode", run.summary.calibration_mode],
      ],
      previews: [
        ["primary", "households"],
        ["secondary", "persons"],
      ],
      warning:
        run.summary.non_converged_count > 0
          ? `${run.summary.non_converged_count} ${run.summary.non_converged_count === 1 ? "geography" : "geographies"} did not converge. Review report.json and the largest residual before using the output.`
          : null,
    };
  }
  return {
    intro: null,
    previewHeading: "Weighted output preview",
    secondaryPreviewHeading: null,
    showSecondaryPreview: false,
    diagnostics: [
      yesNo("Converged", run.summary.converged),
      ["Iterations", run.summary.iterations],
      ["Maximum absolute error", run.summary.max_abs_error],
      ["Seed records", run.summary.seed_records],
    ],
    previews: [["primary", "weights"]],
    warning: null,
  };
}

export function describeResidual(residual) {
  if (!residual)
    return ["Largest residual", "None above tolerance", "web.smallarea.dynamic028"];
  const categories = Object.entries(residual.categories ?? {})
    .map(([key, value]) => `${key}=${value}`)
    .join(", ");
  const location = `${residual.geography} · ${residual.margin}${categories ? ` · ${categories}` : ""}`;
  return [
    "Largest residual",
    `${residual.abs_error} in ${location}`,
    "web.smallarea.residual",
    { error: residual.abs_error, location },
  ];
}

export function workflowTitle(workflow) {
  if (workflow === "model") return "Generate from a prepared model";
  if (workflow === "small_area") return "Small-area linked synthesis";
  return "IPF from margin tables";
}

export function fileLabel(file) {
  return file ? `${file.name} · ${formatBytes(file.size)}` : "Choose one CSV.";
}

export function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  return `${(bytes / 1024).toFixed(bytes < 10240 ? 1 : 0)} KB`;
}
