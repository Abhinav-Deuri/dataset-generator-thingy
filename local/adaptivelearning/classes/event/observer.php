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

namespace local_adaptivelearning\event;

defined('MOODLE_INTERNAL') || die();

class observer {

    /**
     * Handle course module completion event.
     *
     * @param \core\event\course_module_completion_updated $event
     */
    public static function course_module_completion_updated(
        \core\event\course_module_completion_updated $event
    ): void {
        $userid = $event->relateduserid;
        $courseid = $event->courseid;
        $cmid = $event->contextinstanceid;
        $timecreated = $event->timecreated;

        debugging(
            "Adaptive Learning: Completion event captured for user {$userid} in course {$courseid} (cmid: {$cmid})",
            DEBUG_DEVELOPER
        );

        $data = [
            'event_type' => 'module_completion',
            'user_id' => $event->relateduserid,
            'course_id' => $event->courseid,
            'module_id' => $event->contextinstanceid,
            'timestamp' => $event->timecreated,
            'context' => ['completion_state' => $event->other['completionstate'] ?? null],
        ];
        \local_adaptivelearning\api\engagement_client::send_event($data);
    }

    /**
     * Handle user login event.
     *
     * @param \core\event\user_loggedin $event
     */
    public static function user_loggedin(\core\event\user_loggedin $event): void {
        $userid = $event->userid;
        $timecreated = $event->timecreated;

        debugging(
            "Adaptive Learning: Login event captured for user {$userid}",
            DEBUG_DEVELOPER
        );

        $data = [
            'event_type' => 'login',
            'user_id' => $event->userid,
            'course_id' => null,
            'module_id' => null,
            'timestamp' => $event->timecreated,
            'context' => null,
        ];
        \local_adaptivelearning\api\engagement_client::send_event($data);
    }

    /**
     * Handle course module viewed event.
     *
     * @param \core\event\course_module_viewed $event
     */
    public static function course_module_viewed(
        \core\event\course_module_viewed $event
    ): void {
        $userid = $event->userid;
        $courseid = $event->courseid;
        $cmid = $event->contextinstanceid;
        $timecreated = $event->timecreated;

        debugging(
            "Adaptive Learning: Module viewed event captured for user {$userid} in course {$courseid} (cmid: {$cmid})",
            DEBUG_DEVELOPER
        );

        $data = [
            'event_type' => 'module_viewed',
            'user_id' => $event->userid,
            'course_id' => $event->courseid,
            'module_id' => $event->contextinstanceid,
            'timestamp' => $event->timecreated,
            'context' => null,
        ];
        \local_adaptivelearning\api\engagement_client::send_event($data);
    }
}
