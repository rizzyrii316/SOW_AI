var SOWAIRecommendationAPI = Class.create();
SOWAIRecommendationAPI.prototype = {
    initialize: function () {},

    getRecommendations: function (payloadJson) {
        try {
            var payload = JSON.parse(payloadJson || "{}");
            var msg = new sn_ws.RESTMessageV2();
            msg.setEndpoint(gs.getProperty("x_company.ai_reco.endpoint") + "/api/v1/recommend");
            msg.setHttpMethod("post");
            msg.setRequestHeader("Content-Type", "application/json");
            msg.setRequestHeader("Accept", "application/json");
            msg.setRequestHeader("ngrok-skip-browser-warning", "true");
            msg.setRequestHeader("x-api-key", gs.getProperty("x_company.ai_reco.api_key"));
            msg.setHttpTimeout(240000);
            msg.setRequestBody(JSON.stringify(payload));

            var res = msg.execute();
            var code = res.getStatusCode();
            var body = res.getBody();
            if (code >= 200 && code < 300) return body;

            gs.warn("[SOWAIRecommendationAPI] non-2xx response: " + code + " body=" + body);
            return JSON.stringify({
                error: true,
                message: "Recommendation API error",
                status: code,
                detail: body
            });
        } catch (ex) {
            gs.error("[SOWAIRecommendationAPI] " + ex.message);
            return JSON.stringify({ error: true, message: ex.message });
        }
    },

    type: "SOWAIRecommendationAPI"
};
