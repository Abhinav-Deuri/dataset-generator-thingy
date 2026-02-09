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

namespace local_adaptivelearning\task;

defined('MOODLE_INTERNAL') || die();

/**
 * Scheduled task: sync missed engagement events from Moodle logstore to Flask API.
 * Runs every 15 minutes as a safety net for real-time observer failures.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */
class sync_engagement_events extends \core\task\scheduled_task {

    public function get_name() {
        return get_string('task_sync_engagement', 'local_adaptivelearning');
    }

    public function execute() {
        global $DB;

        $config = get_config('local_adaptivelearning');
        $lastsync = $config->last_engagement_sync ?? (time() - 15 * 60);

        // Query Moodle's standard logstore for events since last sync
        $sql = "SELECT id, eventname, userid, courseid, contextinstanceid, timecreated, other
                FROM {logstore_standard_log}
                WHERE eventname IN (:login, :completion, :viewed)
                  AND timecreated > :since
                ORDER BY timecreated ASC";

        $params = [
            'login' => '\\core\\event\\user_loggedin',
            'completion' => '\\core\\event\\course_module_completion_updated',
            'viewed' => '\\core\\event\\course_module_viewed',
            'since' => $lastsync,
        ];

        $events = $DB->get_records_sql($sql, $params);

        if (empty($events)) {
            mtrace('Adaptive Learning: No events to sync since ' . date('Y-m-d H:i:s', $lastsync));
            return;
        }

        mtrace('Adaptive Learning: Syncing ' . count($events) . ' events since ' . date('Y-m-d H:i:s', $lastsync));

        $batch = array_map(function($event) {
            return [
                'event_type' => self::map_event_type($event->eventname),
                'user_id' => (int)$event->userid,
                'course_id' => $event->courseid ? (int)$event->courseid : null,
                'module_id' => $event->contextinstanceid ? (int)$event->contextinstanceid : null,
                'timestamp' => (int)$event->timecreated,
                'context' => self::extract_context($event),
            ];
        }, $events);

        // POST batch to Flask (Flask handles deduplication via composite unique constraint)
        $result = \local_adaptivelearning\api\engagement_client::send_batch($batch);

        if ($result) {
            set_config('last_engagement_sync', time(), 'local_adaptivelearning');
            mtrace('Adaptive Learning: Batch sync complete (' . count($batch) . ' events sent)');
        } else {
            mtrace('Adaptive Learning: Batch sync failed — will retry on next run');
        }
    }

    /**
     * Map Moodle event class name to our event_type string.
     */
    private static function map_event_type(string $eventname): string {
        $map = [
            '\\core\\event\\user_loggedin' => 'login',
            '\\core\\event\\course_module_completion_updated' => 'module_completion',
            '\\core\\event\\course_module_viewed' => 'module_viewed',
        ];
        return $map[$eventname] ?? 'unknown';
    }

    /**
     * Extract context metadata from event's 'other' field.
     */
    private static function extract_context($event): ?array {
        if (empty($event->other)) {
            return null;
        }
        $other = @unserialize($event->other);
        if ($other === false) {
            // Try JSON decode as fallback
            $other = json_decode($event->other, true);
        }
        if (is_array($other) && isset($other['completionstate'])) {
            return ['completion_state' => $other['completionstate']];
        }
        return null;
    }
}
