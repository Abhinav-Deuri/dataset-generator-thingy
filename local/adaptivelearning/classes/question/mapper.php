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

namespace local_adaptivelearning\question;

defined('MOODLE_INTERNAL') || die();

require_once($CFG->dirroot . '/question/engine/bank.php');

/**
 * Question mapper for CLO classification.
 *
 * Handles loading questions from Moodle question bank, filtering unmapped questions,
 * fetching CLOs, and triggering AI classification.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */
class mapper {

    /**
     * Get all question categories for a course.
     *
     * @param int $courseid Moodle course ID
     * @return array Array of category objects [{id, name, questioncount}]
     */
    public static function get_course_question_categories(int $courseid): array {
        global $DB;

        $context = \context_course::instance($courseid);

        $sql = "SELECT qc.id, qc.name, qc.contextid,
                       COUNT(q.id) as questioncount
                FROM {question_categories} qc
                LEFT JOIN {question} q ON q.category = qc.id AND q.hidden = 0
                WHERE qc.contextid = :contextid
                GROUP BY qc.id, qc.name, qc.contextid
                ORDER BY qc.name ASC";

        $categories = $DB->get_records_sql($sql, ['contextid' => $context->id]);

        return array_values($categories);
    }

    /**
     * Get questions from a specific category.
     *
     * @param int $categoryid Question category ID
     * @return array Array of question data [{id, name, questiontext, qtype, category_name}]
     */
    public static function get_questions_from_category(int $categoryid): array {
        global $DB;

        $category = $DB->get_record('question_categories', ['id' => $categoryid], '*', MUST_EXIST);

        $sql = "SELECT q.id, q.name, q.questiontext, q.qtype
                FROM {question} q
                WHERE q.category = :categoryid AND q.hidden = 0
                ORDER BY q.name ASC";

        $questions = $DB->get_records_sql($sql, ['categoryid' => $categoryid]);

        $result = [];
        foreach ($questions as $q) {
            $result[] = [
                'id' => $q->id,
                'name' => $q->name,
                'questiontext' => strip_tags($q->questiontext),
                'qtype' => $q->qtype,
                'category_name' => $category->name,
            ];
        }

        return $result;
    }

    /**
     * Get all unmapped questions for a course.
     *
     * Returns questions that don't have an existing mapping in local_adaptivelearning_qclo.
     *
     * @param int $courseid Moodle course ID
     * @return array Array of question objects
     */
    public static function get_unmapped_questions(int $courseid): array {
        global $DB;

        $context = \context_course::instance($courseid);

        $sql = "SELECT q.id, q.name, q.questiontext, q.qtype, qc.name as category_name
                FROM {question} q
                INNER JOIN {question_categories} qc ON qc.id = q.category
                LEFT JOIN {local_adaptivelearning_qclo} m ON m.questionid = q.id AND m.courseid = :courseid
                WHERE qc.contextid = :contextid
                  AND q.hidden = 0
                  AND m.id IS NULL
                ORDER BY qc.name, q.name";

        $questions = $DB->get_records_sql($sql, [
            'courseid' => $courseid,
            'contextid' => $context->id,
        ]);

        $result = [];
        foreach ($questions as $q) {
            $result[] = [
                'id' => $q->id,
                'name' => $q->name,
                'questiontext' => strip_tags($q->questiontext),
                'qtype' => $q->qtype,
                'category_name' => $q->category_name,
            ];
        }

        return $result;
    }

    /**
     * Get verified CLOs for a course.
     *
     * @param int $courseid Moodle course ID
     * @return array Array of CLO objects, or empty array on failure
     */
    public static function get_course_clos(int $courseid): array {
        $result = \local_adaptivelearning\api\assessment_client::get_course_clos($courseid);

        if ($result === false) {
            return [];
        }

        return $result;
    }

    /**
     * Trigger AI classification for a batch of questions.
     *
     * Calls Flask API to classify questions, then stores results in Moodle database.
     *
     * @param int $courseid Moodle course ID
     * @param array $questions Array of question objects
     * @param array $clos Array of CLO objects
     * @return array Results array with stats {classified, low_confidence, errors}
     */
    public static function trigger_classification(int $courseid, array $questions, array $clos): array {
        global $DB, $USER;

        if (empty($questions)) {
            return ['classified' => 0, 'low_confidence' => 0, 'errors' => ['No questions to classify']];
        }

        if (empty($clos)) {
            return ['classified' => 0, 'low_confidence' => 0, 'errors' => ['No CLOs found for course']];
        }

        // Extract CLO texts and IDs
        $clo_texts = array_column($clos, 'clo_text');
        $clo_ids = array_column($clos, 'id');

        // Prepare questions for API (Flask expects question_id, question_text, question_name)
        $api_questions = [];
        foreach ($questions as $q) {
            $api_questions[] = [
                'question_id' => $q['id'],
                'question_text' => $q['questiontext'],
                'question_name' => $q['name'],
            ];
        }

        // Call Flask API
        $response = \local_adaptivelearning\api\assessment_client::classify_batch(
            $courseid,
            $api_questions,
            $clo_texts,
            $clo_ids,
            0.5
        );

        if ($response === false) {
            return ['classified' => 0, 'low_confidence' => 0, 'errors' => ['API call failed']];
        }

        // Store mappings in Moodle database
        $classified = 0;
        $low_confidence = 0;
        $errors = [];
        $now = time();

        foreach ($response as $mapping) {
            try {
                $record = new \stdClass();
                $record->questionid = $mapping['question_id'];
                $record->courseid = $courseid;
                $record->cloid = $mapping['clo_id'];
                $record->clotext = $mapping['clo_text'];
                $record->confidencescore = $mapping['confidence_score'];
                $record->bloomslevel = $mapping['blooms_level'];
                $record->bloomsconfidence = $mapping['blooms_confidence'];
                $record->status = 'unverified';
                $record->questiontext = $mapping['question_text'];
                $record->questionname = $mapping['question_name'];
                $record->allcandidates = json_encode($mapping['all_candidates']);
                $record->reviewedby = null;
                $record->reviewedat = null;
                $record->timecreated = $now;
                $record->timemodified = $now;

                // Use upsert pattern: check if mapping exists, update or insert
                $existing = $DB->get_record('local_adaptivelearning_qclo', [
                    'questionid' => $record->questionid,
                    'courseid' => $record->courseid,
                ]);

                if ($existing) {
                    $record->id = $existing->id;
                    $record->timecreated = $existing->timecreated; // Preserve original creation time
                    $DB->update_record('local_adaptivelearning_qclo', $record);
                } else {
                    $DB->insert_record('local_adaptivelearning_qclo', $record);
                }

                $classified++;

                if ($mapping['confidence_score'] < 0.6) {
                    $low_confidence++;
                }
            } catch (\Exception $e) {
                $errors[] = "Failed to store mapping for question {$mapping['question_id']}: " . $e->getMessage();
            }
        }

        return [
            'classified' => $classified,
            'low_confidence' => $low_confidence,
            'errors' => $errors,
        ];
    }
}
