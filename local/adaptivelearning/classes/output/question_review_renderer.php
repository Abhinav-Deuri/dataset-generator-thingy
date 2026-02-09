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

namespace local_adaptivelearning\output;

defined('MOODLE_INTERNAL') || die();

/**
 * Renderer for question review interface.
 *
 * Prepares mapping data for display in mustache template with confidence tiers,
 * CLO candidates, and inline editing support.
 *
 * @package local_adaptivelearning
 * @copyright 2026 SIU
 * @license http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */
class question_review_renderer {

    /**
     * Prepare review data for mustache template.
     *
     * Adds confidence tiers, CLO candidates, truncated text, answer choices.
     *
     * @param array $mappings Array of mapping records from database
     * @return array Prepared data for template
     */
    public static function prepare_review_data(array $mappings): array {
        global $DB;

        $prepared = [];

        foreach ($mappings as $mapping) {
            // Compute confidence display
            $confidence_score = (float)$mapping->confidencescore;
            $confidence_pct = round($confidence_score * 100) . '%';

            if ($confidence_score >= 0.8) {
                $confidence_class = 'badge-success';
                $confidence_tier = 'High';
            } else if ($confidence_score >= 0.6) {
                $confidence_class = 'badge-warning';
                $confidence_tier = 'Medium';
            } else {
                $confidence_class = 'badge-danger';
                $confidence_tier = 'Low';
            }

            $is_low_confidence = $confidence_score < 0.6;

            // Parse CLO candidates
            $all_candidates = json_decode($mapping->allcandidates, true) ?? [];
            $clo_candidates = [];

            foreach ($all_candidates as $candidate) {
                $clo_candidates[] = [
                    'id' => $candidate['clo_id'],
                    'text' => self::truncate_text($candidate['clo_text'], 60),
                    'selected' => ($candidate['clo_id'] == $mapping->cloid),
                ];
            }

            // Truncate question text for display
            $questiontext_preview = self::truncate_text($mapping->questiontext, 200);

            // Status badge class
            $status_class = self::get_status_badge_class($mapping->status);

            // Load answer choices for multichoice questions
            $answers = [];
            $question = $DB->get_record('question', ['id' => $mapping->questionid]);

            if ($question && in_array($question->qtype, ['multichoice', 'truefalse'])) {
                $answer_records = $DB->get_records('question_answers', ['question' => $question->id]);
                foreach ($answer_records as $ans) {
                    $answers[] = [
                        'id' => $ans->id,
                        'text' => strip_tags($ans->answer),
                    ];
                }
            }

            $prepared[] = [
                'id' => $mapping->id,
                'questionid' => $mapping->questionid,
                'questionname' => $mapping->questionname,
                'questiontext' => $questiontext_preview,
                'questiontext_full' => $mapping->questiontext,
                'clo_current' => $mapping->cloid,
                'clo_candidates' => $clo_candidates,
                'confidence_pct' => $confidence_pct,
                'confidence_class' => $confidence_class,
                'confidence_tier' => $confidence_tier,
                'bloomslevel' => $mapping->bloomslevel,
                'status' => $mapping->status,
                'status_class' => $status_class,
                'is_low_confidence' => $is_low_confidence,
                'answers' => $answers,
            ];
        }

        return $prepared;
    }

    /**
     * Truncate text to specified length with ellipsis.
     *
     * @param string $text Text to truncate
     * @param int $length Maximum length
     * @return string Truncated text
     */
    private static function truncate_text(string $text, int $length): string {
        $text = strip_tags($text);
        if (strlen($text) <= $length) {
            return $text;
        }
        return substr($text, 0, $length) . '...';
    }

    /**
     * Get CSS badge class for status.
     *
     * @param string $status Status (unverified/approved/rejected)
     * @return string CSS class
     */
    private static function get_status_badge_class(string $status): string {
        switch ($status) {
            case 'approved':
                return 'badge-success';
            case 'rejected':
                return 'badge-danger';
            case 'unverified':
            default:
                return 'badge-secondary';
        }
    }
}
