package com.hypebeast.ffm;

import com.fasterxml.jackson.databind.JsonNode;

public record RecommendationRow(
    String playerId,
    String name,
    String team,
    String position,
    double score,
    double vor,
    String need,
    Double consensusAdp,
    String returnStatus,
    boolean reviewRequired) {

  public static RecommendationRow fromJson(JsonNode recommendation) {
    return new RecommendationRow(
        recommendation.path("player_id").asText(),
        recommendation.path("name").asText(),
        recommendation.path("team").asText(),
        recommendation.path("position").asText(),
        recommendation.path("score").asDouble(),
        recommendation.path("vor").asDouble(),
        recommendation.path("need").asText(),
        optionalDouble(recommendation.get("consensus_adp")),
        recommendation.path("return_status").asText(),
        recommendation.path("review_required").asBoolean(false));
  }

  private static Double optionalDouble(JsonNode value) {
    if (value == null || value.isNull()) {
      return null;
    }

    return value.asDouble();
  }
}
