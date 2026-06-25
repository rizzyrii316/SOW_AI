var SOWAIRecoAjax = Class.create();
SOWAIRecoAjax.prototype = Object.extendsObject(AbstractAjaxProcessor, {
    fetch: function () {
        var issue = this.getParameter("sysparm_issue_description") || "";
        var shortDesc = this.getParameter("sysparm_short_description") || "";
        var category = this.getParameter("sysparm_category") || "";
        var subcategory = this.getParameter("sysparm_subcategory") || "";
        var channel = this.getParameter("sysparm_channel") || "";
        var interactionSysId = this.getParameter("sysparm_interaction_sys_id") || "";

        var payload = {
            issue_description: issue,
            short_description: shortDesc,
            category: category,
            subcategory: subcategory,
            channel: channel,
            interaction_sys_id: interactionSysId
        };

        return new SOWAIRecommendationAPI().getRecommendations(JSON.stringify(payload));
    },

    isPublic: function () {
        return false;
    },

    type: "SOWAIRecoAjax"
});
