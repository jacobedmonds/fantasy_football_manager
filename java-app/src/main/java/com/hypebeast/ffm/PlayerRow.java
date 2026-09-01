package com.hypebeast.ffm;

import com.fasterxml.jackson.databind.JsonNode;

public record PlayerRow(
    String playerId,
    String name,
    String team,
    String position,
    Double projectedPoints,
    Double vor,
    Integer modelRank,
    Integer tier,
    Double consensusAdp,
    String valueLabel,
    boolean reviewRequired,
    boolean projectionEstimate) {

  public static PlayerRow fromJson(JsonNode player) {
    return new PlayerRow(
        player.path("player_id").asText(),
        player.path("name").asText(),
        player.path("team").asText(),
        player.path("position").asText(),
        optionalDouble(player.get("projected_points")),
        optionalDouble(player.get("vor")),
        optionalInteger(player.get("model_rank")),
        optionalInteger(player.get("tier")),
        optionalDouble(player.get("consensus_adp")),
        player.path("value_label").asText(""),
        player.path("review_required").asBoolean(false),
        player.path("projection_is_estimate").asBoolean(false));
  }

  private static Double optionalDouble(JsonNode value) {
    if (value == null || value.isNull()) {
      return null;
    }

    return value.asDouble();
  }

  private static Integer optionalInteger(JsonNode value) {
    if (value == null || value.isNull()) {
      return null;
    }

    return value.asInt();
  }
}
