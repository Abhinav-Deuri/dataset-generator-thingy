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
 * AMD module for question review AJAX actions.
 *
 * Handles approve, reject, edit, and CLO update actions via AJAX.
 *
 * @module     local_adaptivelearning/review_actions
 * @copyright  2026 SIU
 * @license    http://www.gnu.org/copyleft/gpl.html GNU GPL v3 or later
 */

define(['jquery', 'core/ajax', 'core/notification'], function($, Ajax, Notification) {

    var courseid;
    var sesskey;

    /**
     * Initialize the module.
     *
     * @param {Object} params Parameters passed from PHP
     */
    var init = function(params) {
        courseid = params.courseid;
        sesskey = params.sesskey;

        // Approve button handler
        $('.approve-btn').on('click', function() {
            var mappingid = $(this).data('mappingid');
            updateMapping(mappingid, 'approve', $(this).closest('tr'));
        });

        // Reject button handler
        $('.reject-btn').on('click', function() {
            var mappingid = $(this).data('mappingid');
            updateMapping(mappingid, 'reject', $(this).closest('tr'));
        });

        // Edit button handler
        $('.edit-btn').on('click', function() {
            var row = $(this).closest('tr');
            row.find('.question-display').hide();
            row.find('.question-edit').show();
            $(this).prop('disabled', true);
        });

        // Cancel edit button handler
        $('.cancel-edit').on('click', function() {
            var row = $(this).closest('tr');
            row.find('.question-display').show();
            row.find('.question-edit').hide();
            row.find('.edit-btn').prop('disabled', false);
        });

        // Save edit button handler
        $('.save-edit').on('click', function() {
            var mappingid = $(this).data('mappingid');
            var row = $(this).closest('tr');
            saveEdit(mappingid, row);
        });

        // CLO dropdown change handler
        $('.clo-select').on('change', function() {
            var mappingid = $(this).data('mappingid');
            var cloid = $(this).val();
            updateCLO(mappingid, cloid, $(this).closest('tr'));
        });

        // Bulk approve button handler
        $('#bulk-approve-btn').on('click', function() {
            bulkApproveUnverified();
        });
    };

    /**
     * Update mapping status (approve/reject).
     *
     * @param {Number} mappingid Mapping ID
     * @param {String} action Action (approve/reject)
     * @param {jQuery} row Table row element
     */
    var updateMapping = function(mappingid, action, row) {
        $.ajax({
            url: M.cfg.wwwroot + '/local/adaptivelearning/ajax/update_mapping.php',
            type: 'POST',
            data: {
                sesskey: sesskey,
                mappingid: mappingid,
                action: action
            },
            dataType: 'json',
            success: function(response) {
                if (response.success) {
                    Notification.addNotification({
                        message: response.message,
                        type: 'success'
                    });

                    // Update status badge in row
                    var statusCell = row.find('.status-cell');
                    var newStatus = action === 'approve' ? 'approved' : 'rejected';
                    var badgeClass = action === 'approve' ? 'badge-success' : 'badge-danger';

                    statusCell.html('<span class="badge ' + badgeClass + '">' + newStatus + '</span>');

                    // Optionally fade out rejected rows
                    if (action === 'reject') {
                        row.addClass('table-secondary');
                    }
                } else {
                    Notification.addNotification({
                        message: response.message || 'Failed to update mapping',
                        type: 'error'
                    });
                }
            },
            error: function() {
                Notification.addNotification({
                    message: 'Network error occurred',
                    type: 'error'
                });
            }
        });
    };

    /**
     * Save edited question text and answers.
     *
     * @param {Number} mappingid Mapping ID
     * @param {jQuery} row Table row element
     */
    var saveEdit = function(mappingid, row) {
        var questiontext = row.find('.question-text-input').val();
        var answers = [];

        row.find('.answer-input').each(function() {
            answers.push({
                id: $(this).data('answerid'),
                text: $(this).val()
            });
        });

        $.ajax({
            url: M.cfg.wwwroot + '/local/adaptivelearning/ajax/update_mapping.php',
            type: 'POST',
            data: {
                sesskey: sesskey,
                mappingid: mappingid,
                action: 'edit',
                questiontext: questiontext,
                answers: JSON.stringify(answers)
            },
            dataType: 'json',
            success: function(response) {
                if (response.success) {
                    Notification.addNotification({
                        message: response.message,
                        type: 'success'
                    });

                    // Update display text
                    var preview = questiontext.substring(0, 200);
                    if (questiontext.length > 200) {
                        preview += '...';
                    }
                    row.find('.question-text-preview').text(preview);

                    // Hide edit mode
                    row.find('.question-display').show();
                    row.find('.question-edit').hide();
                    row.find('.edit-btn').prop('disabled', false);
                } else {
                    Notification.addNotification({
                        message: response.message || 'Failed to save edits',
                        type: 'error'
                    });
                }
            },
            error: function() {
                Notification.addNotification({
                    message: 'Network error occurred',
                    type: 'error'
                });
            }
        });
    };

    /**
     * Update CLO assignment.
     *
     * @param {Number} mappingid Mapping ID
     * @param {Number} cloid New CLO ID
     * @param {jQuery} row Table row element
     */
    var updateCLO = function(mappingid, cloid, row) {
        $.ajax({
            url: M.cfg.wwwroot + '/local/adaptivelearning/ajax/update_mapping.php',
            type: 'POST',
            data: {
                sesskey: sesskey,
                mappingid: mappingid,
                action: 'update_clo',
                cloid: cloid
            },
            dataType: 'json',
            success: function(response) {
                if (response.success) {
                    Notification.addNotification({
                        message: response.message,
                        type: 'success'
                    });
                } else {
                    Notification.addNotification({
                        message: response.message || 'Failed to update CLO',
                        type: 'error'
                    });
                }
            },
            error: function() {
                Notification.addNotification({
                    message: 'Network error occurred',
                    type: 'error'
                });
            }
        });
    };

    /**
     * Bulk approve all unverified mappings.
     */
    var bulkApproveUnverified = function() {
        if (!confirm('Approve all unverified mappings?')) {
            return;
        }

        $.ajax({
            url: M.cfg.wwwroot + '/local/adaptivelearning/ajax/update_mapping.php',
            type: 'POST',
            data: {
                sesskey: sesskey,
                action: 'bulk_approve',
                courseid: courseid
            },
            dataType: 'json',
            success: function(response) {
                if (response.success) {
                    Notification.addNotification({
                        message: response.message,
                        type: 'success'
                    });

                    // Reload page to show updated statuses
                    location.reload();
                } else {
                    Notification.addNotification({
                        message: response.message || 'Failed to bulk approve',
                        type: 'error'
                    });
                }
            },
            error: function() {
                Notification.addNotification({
                    message: 'Network error occurred',
                    type: 'error'
                });
            }
        });
    };

    return {
        init: init
    };
});
