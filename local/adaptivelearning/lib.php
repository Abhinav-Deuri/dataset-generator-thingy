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

defined('MOODLE_INTERNAL') || die();

// Core functions for local_adaptivelearning. Keep minimal per Moodle best practices.

/**
 * Extend course navigation to add Adaptive Learning assessment pages.
 *
 * Adds navigation links for question mapping, review, and quiz assembly
 * if the user has the managequestions capability.
 *
 * @param navigation_node $parentnode The parent navigation node
 * @param stdClass $course The course object
 * @param context_course $context The course context
 */
function local_adaptivelearning_extend_navigation_course($parentnode, $course, $context) {
    // Check if user has permission to manage questions
    if (!has_capability('local/adaptivelearning:managequestions', $context)) {
        return;
    }

    // Create parent node for Adaptive Learning
    $adaptivenode = $parentnode->add(
        get_string('adaptivelearning', 'local_adaptivelearning'),
        null,
        navigation_node::TYPE_CONTAINER,
        null,
        'adaptivelearning',
        new pix_icon('i/report', '')
    );

    // Add child nodes for each assessment page
    $adaptivenode->add(
        get_string('mapquestions', 'local_adaptivelearning'),
        new moodle_url('/local/adaptivelearning/pages/map_questions.php', ['courseid' => $course->id]),
        navigation_node::TYPE_SETTING,
        null,
        'mapquestions',
        new pix_icon('i/questions', '')
    );

    $adaptivenode->add(
        get_string('reviewmappings', 'local_adaptivelearning'),
        new moodle_url('/local/adaptivelearning/pages/review_questions.php', ['courseid' => $course->id]),
        navigation_node::TYPE_SETTING,
        null,
        'reviewmappings',
        new pix_icon('i/valid', '')
    );

    $adaptivenode->add(
        get_string('assemblequiz', 'local_adaptivelearning'),
        new moodle_url('/local/adaptivelearning/pages/assemble_quiz.php', ['courseid' => $course->id]),
        navigation_node::TYPE_SETTING,
        null,
        'assemblequiz',
        new pix_icon('i/outcomes', '')
    );
}
