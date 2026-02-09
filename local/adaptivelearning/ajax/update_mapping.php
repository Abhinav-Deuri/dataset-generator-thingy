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

/**
 * AJAX endpoint for updating question-CLO mappings.
 *
 * Handles approve, reject, edit, update_clo, and bulk_approve actions.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */

define('AJAX_SCRIPT', true);

require_once(__DIR__ . '/../../../../config.php');

// Require session key for CSRF protection
require_sesskey();

global $DB, $USER;

$action = required_param('action', PARAM_ALPHA);

// Route to appropriate handler
switch ($action) {
    case 'approve':
        handle_approve();
        break;

    case 'reject':
        handle_reject();
        break;

    case 'edit':
        handle_edit();
        break;

    case 'update_clo':
        handle_update_clo();
        break;

    case 'bulk_approve':
        handle_bulk_approve();
        break;

    default:
        send_response(false, 'Invalid action');
}

/**
 * Handle approve action.
 */
function handle_approve() {
    global $DB, $USER;

    $mappingid = required_param('mappingid', PARAM_INT);

    $mapping = $DB->get_record('local_adaptivelearning_qclo', ['id' => $mappingid], '*', MUST_EXIST);

    // Check capability
    $context = context_course::instance($mapping->courseid);
    require_capability('local/adaptivelearning:managequestions', $context);

    // Update mapping
    $mapping->status = 'approved';
    $mapping->reviewedby = $USER->id;
    $mapping->reviewedat = time();
    $mapping->timemodified = time();

    $DB->update_record('local_adaptivelearning_qclo', $mapping);

    send_response(true, 'Mapping approved successfully');
}

/**
 * Handle reject action.
 */
function handle_reject() {
    global $DB, $USER;

    $mappingid = required_param('mappingid', PARAM_INT);

    $mapping = $DB->get_record('local_adaptivelearning_qclo', ['id' => $mappingid], '*', MUST_EXIST);

    // Check capability
    $context = context_course::instance($mapping->courseid);
    require_capability('local/adaptivelearning:managequestions', $context);

    // Update mapping
    $mapping->status = 'rejected';
    $mapping->reviewedby = $USER->id;
    $mapping->reviewedat = time();
    $mapping->timemodified = time();

    $DB->update_record('local_adaptivelearning_qclo', $mapping);

    send_response(true, 'Mapping rejected successfully');
}

/**
 * Handle edit action (update question text and answers).
 */
function handle_edit() {
    global $DB, $USER;

    $mappingid = required_param('mappingid', PARAM_INT);
    $questiontext = required_param('questiontext', PARAM_RAW);
    $answers_json = optional_param('answers', '[]', PARAM_RAW);

    $mapping = $DB->get_record('local_adaptivelearning_qclo', ['id' => $mappingid], '*', MUST_EXIST);

    // Check capability
    $context = context_course::instance($mapping->courseid);
    require_capability('local/adaptivelearning:managequestions', $context);

    // Update mapping record
    $mapping->questiontext = $questiontext;
    $mapping->timemodified = time();
    $DB->update_record('local_adaptivelearning_qclo', $mapping);

    // Update question in Moodle question bank
    $question = $DB->get_record('question', ['id' => $mapping->questionid], '*', MUST_EXIST);
    $question->questiontext = $questiontext;
    $question->timemodified = time();
    $DB->update_record('question', $question);

    // Update answers if provided
    $answers = json_decode($answers_json, true);
    if (!empty($answers)) {
        foreach ($answers as $answer) {
            if (isset($answer['id']) && isset($answer['text'])) {
                $answer_record = $DB->get_record('question_answers', ['id' => $answer['id']]);
                if ($answer_record) {
                    $answer_record->answer = $answer['text'];
                    $DB->update_record('question_answers', $answer_record);
                }
            }
        }
    }

    send_response(true, 'Question updated successfully');
}

/**
 * Handle update_clo action (change CLO assignment).
 */
function handle_update_clo() {
    global $DB, $USER;

    $mappingid = required_param('mappingid', PARAM_INT);
    $cloid = required_param('cloid', PARAM_INT);

    $mapping = $DB->get_record('local_adaptivelearning_qclo', ['id' => $mappingid], '*', MUST_EXIST);

    // Check capability
    $context = context_course::instance($mapping->courseid);
    require_capability('local/adaptivelearning:managequestions', $context);

    // Get new CLO text from all_candidates
    $all_candidates = json_decode($mapping->allcandidates, true) ?? [];
    $new_clo_text = '';

    foreach ($all_candidates as $candidate) {
        if ($candidate['clo_id'] == $cloid) {
            $new_clo_text = $candidate['clo_text'];
            break;
        }
    }

    if (empty($new_clo_text)) {
        send_response(false, 'Invalid CLO selected');
        return;
    }

    // Update mapping
    $mapping->cloid = $cloid;
    $mapping->clotext = $new_clo_text;
    $mapping->status = 'unverified'; // Reset to unverified when CLO changed
    $mapping->timemodified = time();

    $DB->update_record('local_adaptivelearning_qclo', $mapping);

    send_response(true, 'CLO updated successfully');
}

/**
 * Handle bulk_approve action (approve all unverified mappings).
 */
function handle_bulk_approve() {
    global $DB, $USER;

    $courseid = required_param('courseid', PARAM_INT);

    // Check capability
    $context = context_course::instance($courseid);
    require_capability('local/adaptivelearning:managequestions', $context);

    // Get all unverified mappings
    $mappings = $DB->get_records('local_adaptivelearning_qclo', [
        'courseid' => $courseid,
        'status' => 'unverified',
    ]);

    $count = 0;
    $now = time();

    foreach ($mappings as $mapping) {
        $mapping->status = 'approved';
        $mapping->reviewedby = $USER->id;
        $mapping->reviewedat = $now;
        $mapping->timemodified = $now;

        $DB->update_record('local_adaptivelearning_qclo', $mapping);
        $count++;
    }

    send_response(true, "Approved {$count} mappings successfully");
}

/**
 * Send JSON response and exit.
 *
 * @param bool $success Success flag
 * @param string $message Message
 */
function send_response(bool $success, string $message) {
    header('Content-Type: application/json');
    echo json_encode([
        'success' => $success,
        'message' => $message,
    ]);
    exit;
}
