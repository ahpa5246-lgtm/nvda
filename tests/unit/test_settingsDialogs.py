# A part of NonVisual Desktop Access (NVDA)
# Copyright (C) 2026 NV Access Limited
# This file may be used under the terms of the GNU General Public License, version 2 or later, as modified by the NVDA license.
# For full terms and any additional permissions, see the NVDA license file: https://github.com/nvaccess/nvda/blob/master/copying.txt

import unittest
from unittest.mock import Mock

import wx

from gui.settingsDialogs import MultiCategorySettingsDialog


class TestMultiCategorySettingsDialog(unittest.TestCase):
	def setUp(self) -> None:
		self.dialog = Mock()
		self.dialog.catListCtrl.HasFocus.return_value = False
		self.event = Mock(spec=wx.KeyEvent)
		self.event.GetKeyCode.return_value = wx.WXK_F6
		self.event.GetModifiers.return_value = wx.MOD_NONE
		self.event.ControlDown.return_value = False
		self.event.ShiftDown.return_value = False

	def test_f6FocusesCategoryList(self) -> None:
		MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
		self.dialog.catListCtrl.SetFocus.assert_called_once_with()
		self.dialog.currentCategory.SetFocus.assert_not_called()
		self.event.Skip.assert_not_called()

	def test_f6FocusesCurrentPanelFromCategoryList(self) -> None:
		self.dialog.catListCtrl.HasFocus.return_value = True
		MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
		self.dialog.currentCategory.SetFocus.assert_called_once_with()
		self.dialog.catListCtrl.SetFocus.assert_not_called()
		self.event.Skip.assert_not_called()

	def test_f6WithModifiersIsNotConsumed(self) -> None:
		for modifier in (wx.MOD_ALT, wx.MOD_CONTROL, wx.MOD_SHIFT, wx.MOD_WIN):
			with self.subTest(modifier=modifier):
				self.event.reset_mock()
				self.event.GetModifiers.return_value = modifier
				self.event.ControlDown.return_value = modifier == wx.MOD_CONTROL
				MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
				self.event.Skip.assert_called_once_with()
				self.dialog.catListCtrl.SetFocus.assert_not_called()
				self.dialog.currentCategory.SetFocus.assert_not_called()

	def test_f6BeforeListIsConstructedIsNotConsumed(self) -> None:
		self.dialog.catListCtrl = None
		MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
		self.event.Skip.assert_called_once_with()

	def test_f6WithoutCurrentPanelKeepsFocusOnList(self) -> None:
		self.dialog.catListCtrl.HasFocus.return_value = True
		self.dialog.currentCategory = None
		MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
		self.dialog.catListCtrl.SetFocus.assert_called_once_with()
		self.event.Skip.assert_not_called()

	def test_unrelatedKeyIsNotConsumed(self) -> None:
		self.event.GetKeyCode.return_value = ord("A")
		MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
		self.event.Skip.assert_called_once_with()
		self.dialog.catListCtrl.SetFocus.assert_not_called()
		self.dialog.currentCategory.SetFocus.assert_not_called()

	def test_controlTabStillCyclesCategories(self) -> None:
		self.event.GetKeyCode.return_value = wx.WXK_TAB
		self.event.ControlDown.return_value = True
		self.dialog.catListCtrl.GetFirstSelected.return_value = 2
		self.dialog.catListCtrl.ItemCount = 3
		MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
		self.dialog.catListCtrl.Select.assert_called_once_with(0)
		self.dialog.catListCtrl.Focus.assert_called_once_with(0)
		self.dialog.currentCategory.SetFocus.assert_called_once_with()
		self.event.Skip.assert_not_called()

	def test_controlShiftTabStillCyclesBackwards(self) -> None:
		self.event.GetKeyCode.return_value = wx.WXK_TAB
		self.event.ControlDown.return_value = True
		self.event.ShiftDown.return_value = True
		self.dialog.catListCtrl.HasFocus.return_value = True
		self.dialog.catListCtrl.GetFirstSelected.return_value = 0
		self.dialog.catListCtrl.ItemCount = 3
		MultiCategorySettingsDialog.onCharHook(self.dialog, self.event)
		self.dialog.catListCtrl.Select.assert_called_once_with(2)
		self.dialog.catListCtrl.Focus.assert_called_once_with(2)
		self.dialog.currentCategory.SetFocus.assert_not_called()
		self.event.Skip.assert_not_called()
