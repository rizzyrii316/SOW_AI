function onLoad(g_form) {
    if (typeof window.SOWRecoController === "undefined") {
        window.SOWRecoController = new InteractionRecommendationController(g_form);
    }
}

function onChange(control, oldValue, newValue, isLoading, isTemplate) {
    if (isLoading || isTemplate) return;
    if (
        control &&
        control.name !== "u_issue_description" &&
        control.name !== "description" &&
        control.name !== "u_descriptio0"
    ) return;
    if (!window.SOWRecoController) {
        window.SOWRecoController = new InteractionRecommendationController(g_form);
    }
    window.SOWRecoController.handleIssueInput(newValue || "");
}

function InteractionRecommendationController(g_form) {
    this.g_form = g_form;
    this.debounceTimer = null;
    this.debounceMs = 600;
}

InteractionRecommendationController.prototype.handleIssueInput = function (text) {
    var self = this;
    if ((text || "").length < 8) return;
    if (self.debounceTimer) clearTimeout(self.debounceTimer);
    self.debounceTimer = setTimeout(function () {
        self.fetchRecommendations(text);
    }, self.debounceMs);
};

InteractionRecommendationController.prototype.fetchRecommendations = function (issueText) {
    var ga = new GlideAjax("SOWAIRecoAjax");
    ga.addParam("sysparm_name", "fetch");
    ga.addParam("sysparm_issue_description", issueText);
    ga.addParam("sysparm_short_description", this.g_form.getValue("short_description"));
    ga.addParam("sysparm_category", this.g_form.getValue("category"));
    ga.addParam("sysparm_subcategory", this.g_form.getValue("subcategory"));
    ga.addParam("sysparm_channel", this.g_form.getValue("type"));
    ga.addParam("sysparm_interaction_sys_id", this.g_form.getUniqueValue());

    var self = this;
    ga.getXMLAnswer(function (answer) {
        try {
            var payload = JSON.parse(answer || "{}");
            self.renderCard(payload);
        } catch (e) {
            console.error("AI recommendation parse error", e);
        }
    });
};

InteractionRecommendationController.prototype.renderCard = function (data) {
    if (data.error) {
        this.g_form.clearMessages();
        this.g_form.addErrorMessage("AI recommendation error: " + (data.message || "Unknown error"));
        if (data.detail) {
            console.error("AI recommendation API detail", data.detail);
        }
        return;
    }

    // Uses Workspace scratchpad area via info message as fallback.
    // Replace with a UI Builder custom component for richer UX.
    var lines = [];
    lines.push("Incident Summary: " + (data.incident_summary || ""));
    lines.push("Suggested Resolution Code: " + (data.suggested_resolution_code || ""));
    lines.push("Confidence: " + (data.confidence_score || 0));
    lines.push("Recommended Next Steps:");
    (data.recommended_steps || []).forEach(function (x, i) {
        lines.push((i + 1) + ". " + x);
    });
    lines.push("Similar Historical Incidents:");
    (data.similar_incidents || []).forEach(function (x) {
        lines.push("- " + (x.number || "") + " | " + (x.short_description || ""));
    });
    lines.push("Historical Resolutions:");
    (data.historical_resolutions || []).forEach(function (x) {
        lines.push("- " + x);
    });
    lines.push("AI Disclaimer: " + (data.disclaimer || "Validate before closure."));

    this.g_form.clearMessages();
    this.g_form.addInfoMessage(lines.join("<br/>"));

    // Push into Activity Stream draft via work notes field for SOW visibility.
    if (this.g_form.hasField("work_notes")) {
        this.g_form.setValue("work_notes", lines.join("\\n"));
    }
};
