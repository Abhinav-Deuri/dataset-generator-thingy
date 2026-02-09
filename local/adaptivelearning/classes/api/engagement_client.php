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
 * HTTP client for communicating with the Flask engagement API.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */
class engagement_client {

    /**
     * Send a single engagement event to Flask API (fire-and-forget, 5-sec timeout).
     *
     * @param array $data Event data (event_type, user_id, course_id, module_id, timestamp, context)
     * @return bool True if POST succeeded, false otherwise
     */
    public static function send_event(array $data): bool {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            debugging('Adaptive Learning: API not configured (missing apiurl or apitoken)', DEBUG_DEVELOPER);
            return false;
        }

        $endpoint = rtrim($apiurl, '/') . '/api/engagement/events';
        return self::post_json($endpoint, $apitoken, $data, 5);
    }

    /**
     * Send a batch of engagement events to Flask API (30-sec timeout for batch).
     *
     * @param array $events Array of event data arrays
     * @return bool True if POST succeeded, false otherwise
     */
    public static function send_batch(array $events): bool {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            mtrace('Adaptive Learning: API not configured (missing apiurl or apitoken)');
            return false;
        }

        $endpoint = rtrim($apiurl, '/') . '/api/engagement/events/batch';
        return self::post_json($endpoint, $apitoken, ['events' => $events], 30);
    }

    /**
     * POST JSON data to a Flask API endpoint using Moodle's curl class.
     *
     * @param string $endpoint Full URL
     * @param string $token Bearer token
     * @param array $data Data to JSON-encode
     * @param int $timeout Timeout in seconds
     * @return bool True on success (HTTP 2xx), false otherwise
     */
    private static function post_json(string $endpoint, string $token, array $data, int $timeout): bool {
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

            return ($httpcode >= 200 && $httpcode < 300);
        } catch (\Exception $e) {
            debugging('Adaptive Learning: Exception during API call: ' . $e->getMessage(), DEBUG_DEVELOPER);
            return false;
        }
    }
}
