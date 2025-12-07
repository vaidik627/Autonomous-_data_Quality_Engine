package com.dqe.validation.service;

import com.dqe.validation.dto.ValidationResponse;
import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.SendResult;
import org.springframework.stereotype.Service;

import java.util.concurrent.CompletableFuture;

/**
 * Kafka producer service for publishing validation results
 */
@Service
@Slf4j
@RequiredArgsConstructor
public class KafkaProducerService {

    private final KafkaTemplate<String, String> kafkaTemplate;
    private final ObjectMapper objectMapper;

    @Value("${kafka.topics.validation-results}")
    private String validationResultsTopic;

    @Value("${kafka.topics.alerts}")
    private String alertsTopic;

    /**
     * Publish validation result to Kafka
     */
    public void publishValidationResult(ValidationResponse response) {
        try {
            String message = objectMapper.writeValueAsString(response);

            CompletableFuture<SendResult<String, String>> future = kafkaTemplate.send(validationResultsTopic,
                    response.getDatasetId(), message);

            future.whenComplete((result, ex) -> {
                if (ex == null) {
                    log.info("Published validation result for dataset: {} to topic: {}",
                            response.getDatasetId(), validationResultsTopic);
                } else {
                    log.error("Failed to publish validation result for dataset: {}",
                            response.getDatasetId(), ex);
                }
            });

            // Publish alert if health score is low
            if (response.getHealthScore() != null &&
                    response.getHealthScore().getOverall() < 70.0) {
                publishAlert(response);
            }

        } catch (Exception e) {
            log.error("Error publishing validation result", e);
        }
    }

    /**
     * Publish alert for low health score
     */
    private void publishAlert(ValidationResponse response) {
        try {
            String alertMessage = String.format(
                    "LOW DATA QUALITY ALERT - Dataset: %s, Health Score: %.2f",
                    response.getDatasetId(),
                    response.getHealthScore().getOverall());

            kafkaTemplate.send(alertsTopic, response.getDatasetId(), alertMessage);
            log.warn("Published alert for low health score: {}", response.getDatasetId());

        } catch (Exception e) {
            log.error("Error publishing alert", e);
        }
    }

    /**
     * Publish custom message to topic
     */
    public void publishMessage(String topic, String key, String message) {
        kafkaTemplate.send(topic, key, message);
        log.debug("Published message to topic: {}", topic);
    }
}
