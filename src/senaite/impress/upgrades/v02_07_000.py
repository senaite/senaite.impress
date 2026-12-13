# -*- coding: utf-8 -*-
#
# This file is part of SENAITE.IMPRESS.
#
# SENAITE.IMPRESS is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by the Free
# Software Foundation, version 2.
#
# This program is distributed in the hope that it will be useful, but WITHOUT
# ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
# details.
#
# You should have received a copy of the GNU General Public License along with
# this program; if not, write to the Free Software Foundation, Inc., 51
# Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.
#
# Copyright 2018-2025 by it's authors.
# Some rights reserved, see README and LICENSE.

from plone.registry.interfaces import IRegistry
from senaite.impress import logger
from senaite.impress.controlpanel import IImpressControlPanel
from zope.component import getUtility

PROFILE_ID = "profile-senaite.impress:default"
DECISION_RULE_RECORD = "senaite.impress.decision_rule"
STORE_INDIVIDUALLY_RECORD = "senaite.impress.store_multireports_individually"


def upgrade(portal_setup):
    """Update to version 2.7.0

    :param portal_setup: The portal_setup tool
    """
    logger.info("Run all import steps from SENAITE IMPRESS ...")
    portal_setup.runAllImportStepsFromProfile(PROFILE_ID)
    logger.info("Run all import steps from SENAITE IMPRESS [DONE]")


def import_report_logo_registry(portal_setup):
    """Import registry to register report_logo field
    """
    logger.info("Import registry from SENAITE IMPRESS ...")
    portal_setup.runImportStepFromProfile(
        PROFILE_ID, "plone.app.registry")
    logger.info("Import registry from SENAITE IMPRESS [DONE]")


def import_paperformats_registry(portal_setup):
    """Import registry for custom paper formats and template mapping
    """
    logger.info("Import registry from SENAITE IMPRESS ...")
    portal_setup.runImportStepFromProfile(
        PROFILE_ID, "plone.app.registry")
    logger.info("Import registry from SENAITE IMPRESS [DONE]")


def import_registry(portal_setup):
    """Import the registry to register new control panel fields
    """
    logger.info("Import registry from SENAITE IMPRESS ...")
    portal_setup.runImportStepFromProfile(
        PROFILE_ID, "plone.app.registry")
    logger.info("Import registry from SENAITE IMPRESS [DONE]")


def add_decision_rule_registry(portal_setup):
    """Register the decision rule field, empty for existing sites

    The decision rule is agreed with the customer (ISO/IEC 17025, 7.1.3), so
    an existing site does not get the default rule. Its reports state a rule
    only when the lab enters it. New sites get the default with the profile.

    The former steps of this version import the whole registry, so the record
    exists already with the default. A rule the lab entered is kept.
    """
    logger.info("Add the decision rule to the registry ...")
    portal_setup.runImportStepFromProfile(
        PROFILE_ID, "plone.app.registry")
    registry = getUtility(IRegistry)
    default = IImpressControlPanel["decision_rule"].default
    if registry.get(DECISION_RULE_RECORD) == default:
        registry[DECISION_RULE_RECORD] = None
    logger.info("Add the decision rule to the registry [DONE]")


def remove_store_individually_registry(portal_setup):
    """Remove the setting to store multi-reports individually

    A multi-report is stored once in its primary sample. It references all
    contained samples, so it shows up in the reports of each of them.
    Reports that were stored individually before are kept.
    """
    logger.info("Remove the multi-report storage setting ...")
    registry = getUtility(IRegistry)
    if STORE_INDIVIDUALLY_RECORD in registry.records:
        del registry.records[STORE_INDIVIDUALLY_RECORD]
    logger.info("Remove the multi-report storage setting [DONE]")


def add_attachment_images_registry(portal_setup):
    """Register the setting how images of attachments are embedded

    Existing sites get the default: scaled and upright images.
    """
    logger.info("Add the attachment images setting ...")
    portal_setup.runImportStepFromProfile(
        PROFILE_ID, "plone.app.registry")
    logger.info("Add the attachment images setting [DONE]")
