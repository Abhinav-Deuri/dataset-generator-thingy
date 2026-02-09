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
 * Question mapping trigger page.
 *
 * Faculty can select a question category and trigger AI classification
 * to map questions to CLOs.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */

require_once(__DIR__ . '/../../../config.php');
require_once($CFG->libdir . '/adminlib.php');

use local_adaptivelearning\question\mapper;

$courseid = required_param('courseid', PARAM_INT);
$categoryid = optional_param('categoryid', 0, PARAM_INT);
$action = optional_param('action', '', PARAM_ALPHA);

// Security checks
$course = $DB->get_record('course', ['id' => $courseid], '*', MUST_EXIST);
require_login($course);
$context = context_course::instance($courseid);
require_capability('local/adaptivelearning:managequestions', $context);

// Page setup
$PAGE->set_url('/local/adaptivelearning/pages/map_questions.php', ['courseid' => $courseid]);
$PAGE->set_context($context);
$PAGE->set_pagelayout('incourse');
$PAGE->set_title(get_string('mapquestions', 'local_adaptivelearning'));
$PAGE->set_heading($course->fullname);

// Process form submission
if ($action === 'classify' && confirm_sesskey()) {
    // Load CLOs
    $clos = mapper::get_course_clos($courseid);

    if (empty($clos)) {
        \core\notification::error('No CLOs found for this course. Please add CLOs first.');
        redirect(new moodle_url('/local/adaptivelearning/pages/map_questions.php', ['courseid' => $courseid]));
    }

    // Load questions
    $questions = [];
    if ($categoryid > 0) {
        $questions = mapper::get_questions_from_category($categoryid);
    } else {
        $questions = mapper::get_unmapped_questions($courseid);
    }

    if (empty($questions)) {
        \core\notification::warning('No questions found to classify.');
        redirect(new moodle_url('/local/adaptivelearning/pages/map_questions.php', ['courseid' => $courseid]));
    }

    // Trigger classification
    $results = mapper::trigger_classification($courseid, $questions, $clos);

    if (!empty($results['errors'])) {
        foreach ($results['errors'] as $error) {
            \core\notification::error($error);
        }
    }

    if ($results['classified'] > 0) {
        $message = "Successfully classified {$results['classified']} questions.";
        if ($results['low_confidence'] > 0) {
            $message .= " {$results['low_confidence']} have low confidence and need review.";
        }
        \core\notification::success($message);

        // Redirect to review page
        redirect(new moodle_url('/local/adaptivelearning/pages/review_questions.php', ['courseid' => $courseid]));
    }
}

// Output header
echo $OUTPUT->header();
echo $OUTPUT->heading(get_string('mapquestions', 'local_adaptivelearning'));

// Show course information
echo html_writer::tag('p', 'Course: ' . format_string($course->fullname));
echo html_writer::tag('p', get_string('mapquestions_desc', 'local_adaptivelearning'));

// Check for CLOs
$clos = mapper::get_course_clos($courseid);
if (empty($clos)) {
    echo $OUTPUT->notification('No CLOs found for this course. Please add CLOs before mapping questions.', 'warning');
    echo $OUTPUT->footer();
    exit;
}

echo html_writer::tag('p', 'Found ' . count($clos) . ' CLO(s) for this course.');

// Load question categories
$categories = mapper::get_course_question_categories($courseid);

if (empty($categories)) {
    echo $OUTPUT->notification(get_string('noquestions', 'local_adaptivelearning'), 'info');
    echo $OUTPUT->footer();
    exit;
}

// Load unmapped questions count
$unmapped = mapper::get_unmapped_questions($courseid);
$unmapped_count = count($unmapped);

echo html_writer::tag('p', html_writer::tag('strong', $unmapped_count . ' unmapped question(s)') . ' available for classification.');

// Display category selection form
echo html_writer::start_tag('form', ['method' => 'post', 'action' => $PAGE->url->out()]);
echo html_writer::empty_tag('input', ['type' => 'hidden', 'name' => 'sesskey', 'value' => sesskey()]);
echo html_writer::empty_tag('input', ['type' => 'hidden', 'name' => 'action', 'value' => 'classify']);

echo html_writer::start_div('form-group');
echo html_writer::tag('label', 'Select Question Category:', ['for' => 'categoryid']);
echo html_writer::start_tag('select', ['name' => 'categoryid', 'id' => 'categoryid', 'class' => 'form-control']);
echo html_writer::tag('option', 'All unmapped questions (' . $unmapped_count . ')', ['value' => '0']);

foreach ($categories as $cat) {
    if ($cat->questioncount > 0) {
        echo html_writer::tag('option',
            format_string($cat->name) . ' (' . $cat->questioncount . ' questions)',
            ['value' => $cat->id]
        );
    }
}

echo html_writer::end_tag('select');
echo html_writer::end_div();

echo html_writer::start_div('form-group mt-3');
echo html_writer::tag('button', 'Start Mapping', [
    'type' => 'submit',
    'class' => 'btn btn-primary',
]);
echo html_writer::end_div();

echo html_writer::end_tag('form');

// Add link to review page
echo html_writer::start_div('mt-4');
echo html_writer::link(
    new moodle_url('/local/adaptivelearning/pages/review_questions.php', ['courseid' => $courseid]),
    'Go to Review Mappings',
    ['class' => 'btn btn-secondary']
);
echo html_writer::end_div();

echo $OUTPUT->footer();
