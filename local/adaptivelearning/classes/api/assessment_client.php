<?php
// This file is part of Moodle - http://moodle.org/
//
// Moodle is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
//
// Moodle is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with Moodle.  If not, see <http://www.gnu.org/licenses/>.

namespace local_adaptivelearning\api;

defined('MOODLE_INTERNAL') || die();

/**
 * HTTP client for communicating with the Flask assessment API.
 *
 * Provides methods for question-CLO classification, Moodle XML export,
 * mapping management, and CLO retrieval.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */
class assessment_client {

    /**
     * Classify a batch of questions against CLOs using Flask AI classification.
     *
     * @param int $courseid Moodle course ID
     * @param array $questions Array of question objects [{question_id, question_text, question_name}]
     * @param array $clo_texts Array of CLO text strings
     * @param array $clo_ids Array of CLO IDs (same order as clo_texts)
     * @param float $threshold Confidence threshold (default 0.5)
     * @return array|false Decoded JSON response with classifications, or false on failure
     */
    public static function classify_batch(int $courseid, array $questions, array $clo_texts, array $clo_ids, float $threshold = 0.5) {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            debugging('Adaptive Learning: API not configured (missing apiurl or apitoken)', DEBUG_DEVELOPER);
            return false;
        }

        $endpoint = rtrim($apiurl, '/') . '/api/questions/classify-batch';
        $data = [
            'questions' => $questions,
            'clo_texts' => $clo_texts,
            'clo_ids' => $clo_ids,
            'course_id' => $courseid,
            'confidence_threshold' => $threshold,
        ];

        return self::post_json($endpoint, $apitoken, $data, 120);
    }

    /**
     * Export questions as Moodle XML via Flask API.
     *
     * @param array $questions Array of question objects to export
     * @return string|false Moodle XML string, or false on failure
     */
    public static function export_moodle_xml(array $questions) {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            debugging('Adaptive Learning: API not configured (missing apiurl or apitoken)', DEBUG_DEVELOPER);
            return false;
        }

        $endpoint = rtrim($apiurl, '/') . '/api/questions/export-moodle-xml';
        $data = ['questions' => $questions];

        $curl = new \curl();
        $curl->setHeader([
            'Authorization: Bearer ' . $apitoken,
            'Content-Type: application/json',
            'Accept: application/xml',
        ]);

        $options = [
            'CURLOPT_TIMEOUT' => 30,
            'CURLOPT_CONNECTTIMEOUT' => 3,
        ];

        try {
            $response = $curl->post($endpoint, json_encode($data), $options);
            $httpcode = $curl->get_info()['http_code'] ?? 0;

            if ($curl->get_errno()) {
                debugging('Adaptive Learning: API call failed: ' . $curl->error, DEBUG_DEVELOPER);
                return false;
            }

            if ($httpcode >= 200 && $httpcode < 300) {
                return $response;
            }

            return false;
        } catch (\Exception $e) {
            debugging('Adaptive Learning: Exception during API call: ' . $e->getMessage(), DEBUG_DEVELOPER);
            return false;
        }
    }

    /**
     * Get question-CLO mappings for a course, optionally filtered by status.
     *
     * @param int $courseid Moodle course ID
     * @param string|null $status Filter by status (unverified/approved/rejected), or null for all
     * @return array|false Decoded JSON response with mappings, or false on failure
     */
    public static function get_mappings(int $courseid, ?string $status = null) {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            debugging('Adaptive Learning: API not configured (missing apiurl or apitoken)', DEBUG_DEVELOPER);
            return false;
        }

        $params = ['course_id' => $courseid];
        if ($status !== null) {
            $params['status'] = $status;
        }

        $endpoint = rtrim($apiurl, '/') . '/api/questions/mappings?' . http_build_query($params);
        return self::get_json($endpoint, $apitoken, 10);
    }

    /**
     * Update a question-CLO mapping (e.g., approve/reject).
     *
     * @param int $mappingid Mapping ID
     * @param array $data Update data (e.g., {status: 'approved', reviewed_by: userid})
     * @return array|false Decoded JSON response, or false on failure
     */
    public static function update_mapping(int $mappingid, array $data) {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            debugging('Adaptive Learning: API not configured (missing apiurl or apitoken)', DEBUG_DEVELOPER);
            return false;
        }

        $endpoint = rtrim($apiurl, '/') . '/api/questions/mappings/' . $mappingid;
        return self::patch_json($endpoint, $apitoken, $data, 10);
    }

    /**
     * Get verified CLOs for a course from Flask API.
     *
     * Used by mapper to fetch CLOs before triggering classification.
     *
     * @param int $courseid Moodle course ID
     * @return array|false Array of CLO objects [{id, clo_text, course_id, verified}], or false on failure
     */
    public static function get_course_clos(int $courseid) {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            debugging('Adaptive Learning: API not configured (missing apiurl or apitoken)', DEBUG_DEVELOPER);
            return false;
        }

        $endpoint = rtrim($apiurl, '/') . '/api/courses/' . $courseid . '/clos';
        return self::get_json($endpoint, $apitoken, 10);
    }

    /**
     * POST JSON data to a Flask API endpoint using Moodle's curl class.
     *
     * @param string $endpoint Full URL
     * @param string $token Bearer token
     * @param array $data Data to JSON-encode
     * @param int $timeout Timeout in seconds
     * @return array|false Decoded JSON response, or false on failure
     */
    private static function post_json(string $endpoint, string $token, array $data, int $timeout) {
        $curl = new \curl();
        $curl->setHeader([
            'Authorization: Bearer ' . $token,
            'Content-Type: application/json',
            'Accept: application/json',
        ]);

        $options = [
            'CURLOPT_TIMEOUT' => $timeout,
            'CURLOPT_CONNECTTIMEOUT' => min($timeout, 3),
        ];

        try {
            $response = $curl->post($endpoint, json_encode($data), $options);
            $httpcode = $curl->get_info()['http_code'] ?? 0;

            if ($curl->get_errno()) {
                debugging('Adaptive Learning: API call failed: ' . $curl->error, DEBUG_DEVELOPER);
                return false;
            }

            if ($httpcode >= 200 && $httpcode < 300) {
                return json_decode($response, true);
            }

            return false;
        } catch (\Exception $e) {
            debugging('Adaptive Learning: Exception during API call: ' . $e->getMessage(), DEBUG_DEVELOPER);
            return false;
        }
    }

    /**
     * GET JSON data from a Flask API endpoint using Moodle's curl class.
     *
     * @param string $endpoint Full URL (including query parameters)
     * @param string $token Bearer token
     * @param int $timeout Timeout in seconds
     * @return array|false Decoded JSON response, or false on failure
     */
    private static function get_json(string $endpoint, string $token, int $timeout) {
        $curl = new \curl();
        $curl->setHeader([
            'Authorization: Bearer ' . $token,
            'Accept: application/json',
        ]);

        $options = [
            'CURLOPT_TIMEOUT' => $timeout,
            'CURLOPT_CONNECTTIMEOUT' => min($timeout, 3),
        ];

        try {
            $response = $curl->get($endpoint, [], $options);
            $httpcode = $curl->get_info()['http_code'] ?? 0;

            if ($curl->get_errno()) {
                debugging('Adaptive Learning: API call failed: ' . $curl->error, DEBUG_DEVELOPER);
                return false;
            }

            if ($httpcode >= 200 && $httpcode < 300) {
                return json_decode($response, true);
            }

            return false;
        } catch (\Exception $e) {
            debugging('Adaptive Learning: Exception during API call: ' . $e->getMessage(), DEBUG_DEVELOPER);
            return false;
        }
    }

    /**
     * PATCH JSON data to a Flask API endpoint using Moodle's curl class.
     *
     * @param string $endpoint Full URL
     * @param string $token Bearer token
     * @param array $data Data to JSON-encode
     * @param int $timeout Timeout in seconds
     * @return array|false Decoded JSON response, or false on failure
     */
    private static function patch_json(string $endpoint, string $token, array $data, int $timeout) {
        $curl = new \curl();
        $curl->setHeader([
            'Authorization: Bearer ' . $token,
            'Content-Type: application/json',
            'Accept: application/json',
        ]);

        $options = [
            'CURLOPT_TIMEOUT' => $timeout,
            'CURLOPT_CONNECTTIMEOUT' => min($timeout, 3),
            'CURLOPT_CUSTOMREQUEST' => 'PATCH',
        ];

        try {
            $response = $curl->post($endpoint, json_encode($data), $options);
            $httpcode = $curl->get_info()['http_code'] ?? 0;

            if ($curl->get_errno()) {
                debugging('Adaptive Learning: API call failed: ' . $curl->error, DEBUG_DEVELOPER);
                return false;
            }

            if ($httpcode >= 200 && $httpcode < 300) {
                return json_decode($response, true);
            }

            return false;
        } catch (\Exception $e) {
            debugging('Adaptive Learning: Exception during API call: ' . $e->getMessage(), DEBUG_DEVELOPER);
            return false;
        }
    }
}
