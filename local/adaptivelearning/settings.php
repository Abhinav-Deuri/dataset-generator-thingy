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

if ($hassiteconfig) {
    $settings = new admin_settingpage(
        'local_adaptivelearning',
        get_string('pluginname', 'local_adaptivelearning')
    );

    // Flask API URL setting.
    $settings->add(new admin_setting_configtext(
        'local_adaptivelearning/apiurl',
        get_string('settings_apiurl', 'local_adaptivelearning'),
        get_string('settings_apiurl_desc', 'local_adaptivelearning'),
        '',
        PARAM_URL
    ));

    // API authentication token setting (masked by default).
    $settings->add(new admin_setting_configpasswordunmask(
        'local_adaptivelearning/apitoken',
        get_string('settings_apitoken', 'local_adaptivelearning'),
        get_string('settings_apitoken_desc', 'local_adaptivelearning'),
        ''
    ));

    $ADMIN->add('localplugins', $settings);
}
