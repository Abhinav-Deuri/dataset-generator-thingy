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
 * Question review interface page.
 *
 * Faculty can review, approve, reject, and edit AI-generated question-CLO mappings.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */

require_once(__DIR__ . '/../../../config.php');
require_once($CFG->libdir . '/adminlib.php');

use local_adaptivelearning\output\question_review_renderer;

$courseid = required_param('courseid', PARAM_INT);
$status_filter = optional_param('status', '', PARAM_ALPHA);
$low_confidence_only = optional_param('lowconfidence', 0, PARAM_INT);
$page = optional_param('page', 0, PARAM_INT);
$perpage = 25;

// Security checks
$course = $DB->get_record('course', ['id' => $courseid], '*', MUST_EXIST);
require_login($course);
$context = context_course::instance($courseid);
require_capability('local/adaptivelearning:managequestions', $context);

// Page setup
$PAGE->set_url('/local/adaptivelearning/pages/review_questions.php', [
    'courseid' => $courseid,
    'status' => $status_filter,
    'lowconfidence' => $low_confidence_only,
    'page' => $page,
]);
$PAGE->set_context($context);
$PAGE->set_pagelayout('incourse');
$PAGE->set_title(get_string('reviewmappings', 'local_adaptivelearning'));
$PAGE->set_heading($course->fullname);

// Load AMD module for AJAX handlers
$PAGE->requires->js_call_amd('local_adaptivelearning/review_actions', 'init', [
    'courseid' => $courseid,
    'sesskey' => sesskey(),
]);

// Build query for mappings
$sql_where = 'courseid = :courseid';
$params = ['courseid' => $courseid];

if (!empty($status_filter)) {
    $sql_where .= ' AND status = :status';
    $params['status'] = $status_filter;
}

if ($low_confidence_only) {
    $sql_where .= ' AND confidencescore < 0.6';
}

$sql = "SELECT * FROM {local_adaptivelearning_qclo} WHERE {$sql_where} ORDER BY confidencescore ASC, id DESC";

// Get total count for pagination
$total_count = $DB->count_records_select('local_adaptivelearning_qclo', $sql_where, $params);

// Get mappings for current page
$mappings = $DB->get_records_sql($sql, $params, $page * $perpage, $perpage);

// Calculate statistics
$stats = [
    'total' => $DB->count_records('local_adaptivelearning_qclo', ['courseid' => $courseid]),
    'unverified' => $DB->count_records('local_adaptivelearning_qclo', ['courseid' => $courseid, 'status' => 'unverified']),
    'approved' => $DB->count_records('local_adaptivelearning_qclo', ['courseid' => $courseid, 'status' => 'approved']),
    'rejected' => $DB->count_records('local_adaptivelearning_qclo', ['courseid' => $courseid, 'status' => 'rejected']),
];

$sql_low_confidence = "SELECT COUNT(*) FROM {local_adaptivelearning_qclo} WHERE courseid = :courseid AND confidencescore < 0.6";
$stats['low_confidence'] = $DB->count_records_sql($sql_low_confidence, ['courseid' => $courseid]);

// Output header
echo $OUTPUT->header();
echo $OUTPUT->heading(get_string('reviewmappings', 'local_adaptivelearning'));

// Show statistics
echo html_writer::start_div('card mb-4');
echo html_writer::start_div('card-body');
echo html_writer::tag('h5', 'Mapping Statistics', ['class' => 'card-title']);

echo html_writer::start_tag('ul', ['class' => 'list-unstyled']);
echo html_writer::tag('li', "Total Mappings: {$stats['total']}");
echo html_writer::tag('li', "Unverified: {$stats['unverified']}");
echo html_writer::tag('li', "Approved: {$stats['approved']}");
echo html_writer::tag('li', "Rejected: {$stats['rejected']}");
echo html_writer::tag('li', "Low Confidence (< 60%): {$stats['low_confidence']}", ['class' => 'text-warning']);
echo html_writer::end_tag('ul');
echo html_writer::end_div();
echo html_writer::end_div();

// Filter controls
echo html_writer::start_div('mb-3');
echo html_writer::tag('h6', 'Filters:');

$base_url = new moodle_url('/local/adaptivelearning/pages/review_questions.php', ['courseid' => $courseid]);

echo html_writer::link($base_url, 'All', ['class' => 'btn btn-sm btn-outline-primary mr-2']);
echo html_writer::link(new moodle_url($base_url, ['status' => 'unverified']), 'Unverified', ['class' => 'btn btn-sm btn-outline-secondary mr-2']);
echo html_writer::link(new moodle_url($base_url, ['status' => 'approved']), 'Approved', ['class' => 'btn btn-sm btn-outline-success mr-2']);
echo html_writer::link(new moodle_url($base_url, ['status' => 'rejected']), 'Rejected', ['class' => 'btn btn-sm btn-outline-danger mr-2']);
echo html_writer::link(new moodle_url($base_url, ['lowconfidence' => 1]), 'Low Confidence Only', ['class' => 'btn btn-sm btn-outline-warning']);

echo html_writer::end_div();

// Check if there are mappings
if (empty($mappings)) {
    echo $OUTPUT->notification(get_string('nomappings', 'local_adaptivelearning'), 'info');
    echo html_writer::link(
        new moodle_url('/local/adaptivelearning/pages/map_questions.php', ['courseid' => $courseid]),
        'Go to Map Questions',
        ['class' => 'btn btn-primary']
    );
    echo $OUTPUT->footer();
    exit;
}

// Prepare data for template
$template_data = [
    'mappings' => question_review_renderer::prepare_review_data($mappings),
    'sesskey' => sesskey(),
    'nomappings_text' => get_string('nomappings', 'local_adaptivelearning'),
];

// Render table using mustache template
echo $OUTPUT->render_from_template('local_adaptivelearning/question_review_table', $template_data);

// Pagination
if ($total_count > $perpage) {
    echo $OUTPUT->paging_bar($total_count, $page, $perpage, $PAGE->url);
}

// Bulk actions
if ($stats['unverified'] > 0) {
    echo html_writer::start_div('mt-4');
    echo html_writer::tag('button', 'Approve All Unverified', [
        'class' => 'btn btn-success',
        'id' => 'bulk-approve-btn',
        'data-courseid' => $courseid,
    ]);
    echo html_writer::end_div();
}

// Link back to mapping page
echo html_writer::start_div('mt-4');
echo html_writer::link(
    new moodle_url('/local/adaptivelearning/pages/map_questions.php', ['courseid' => $courseid]),
    'Back to Map Questions',
    ['class' => 'btn btn-secondary']
);
echo html_writer::end_div();

echo $OUTPUT->footer();
