# Claim index — MPTokenIssuanceCreate

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:711-716`; `format_no_fields_present_ok` | format ok (modelling label, no TER) | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:711-716`; `format_all_six_optional_fields` | exactly six fields, all soeOPTIONAL | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:708; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_mptokensv1_off_tem_disabled` | temDISABLED | verified |
| C4 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:31-34; src/xrpld/app/tx/detail/Transactor.h:422-423`; `gate_domain_without_permissioned_domains_disabled` | temDISABLED | verified |
| C5 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:31-34; src/xrpld/app/tx/detail/Transactor.h:422-423`; `gate_domain_without_single_asset_vault_disabled` | temDISABLED | verified |
| C6 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:31-40`; `gate_domain_with_both_features_passes` | gate passes | verified |
| C7 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:36-38; src/xrpld/app/tx/detail/Transactor.h:422-423`; `gate_mutable_without_dynamic_mpt_disabled` | temDISABLED | verified |
| C8 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:36-40`; `gate_mutable_with_dynamic_mpt_passes` | gate passes | verified |
| C9 | `src/xrpld/app/tx/detail/Transactor.h:416-426`; `gate_main_off_precedes_extra_and_flags` | temDISABLED, later checks not reached | verified |
| C10 | `src/xrpld/app/tx/detail/Transactor.h:422-426`; `gate_extra_precedes_flag_mask` | temDISABLED, flag not reached | verified |
| C11 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:43-48; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_zero_pass` | tesSUCCESS | verified |
| C12 | `include/xrpl/protocol/TxFlags.h:148-155; include/xrpl/protocol/LedgerFormats.h:184-189`; `flags_all_six_mpt_bits_pass` | tesSUCCESS | verified |
| C13 | `include/xrpl/protocol/TxFlags.h:145-155; include/xrpl/protocol/LedgerFormats.h:183`; `flags_locked_bit_invalid` | temINVALID_FLAG | verified |
| C14 | `include/xrpl/protocol/TxFlags.h:154-155`; `flags_bit7_invalid` | temINVALID_FLAG | verified |
| C15 | `include/xrpl/protocol/TxFlags.h:60-62,154-155`; `flags_universal_bits_pass` | tesSUCCESS | verified |
| C16 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C17 | `include/xrpl/protocol/TxFlags.h:154-155; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_all_bits_invalid` | temINVALID_FLAG | verified |
| C18 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:55-57`; `preflight_mutable_absent_ok` | tesSUCCESS | verified |
| C19 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:55-57`; `preflight_mutable_zero_invalid` | temINVALID_FLAG | verified |
| C20 | `include/xrpl/protocol/TxFlags.h:159-169; include/xrpl/protocol/LedgerFormats.h:191-198`; `preflight_mutable_all_allowed_bits_ok` | tesSUCCESS | verified |
| C21 | `include/xrpl/protocol/TxFlags.h:167-169`; `preflight_mutable_bit0_invalid` | temINVALID_FLAG | verified |
| C22 | `include/xrpl/protocol/LedgerFormats.h:197; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:55-57`; `preflight_mutable_metadata_bit_ok` | tesSUCCESS | verified |
| C23 | `include/xrpl/protocol/TxFlags.h:167-169`; `preflight_mutable_gap_bit_invalid` | temINVALID_FLAG | verified |
| C24 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:59-67`; `preflight_fee_zero_without_transfer_ok` | tesSUCCESS | verified |
| C25 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:64-67`; `preflight_fee_one_without_transfer_malformed` | temMALFORMED | verified |
| C26 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:59-67`; `preflight_fee_one_with_transfer_ok` | tesSUCCESS | verified |
| C27 | `include/xrpl/protocol/Protocol.h:86; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:61-67`; `preflight_fee_max_with_transfer_ok` | tesSUCCESS | verified |
| C28 | `include/xrpl/protocol/Protocol.h:86; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:61-62`; `preflight_fee_above_max_bad_transfer_fee` | temBAD_TRANSFER_FEE | verified |
| C29 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:61-67`; `preflight_fee_above_max_precedes_transfer_check` | temBAD_TRANSFER_FEE (over-maximum branch) | verified |
| C30 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:70-73`; `preflight_domain_zero_malformed` | temMALFORMED | verified |
| C31 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:75-77`; `preflight_domain_without_require_auth_malformed` | temMALFORMED | verified |
| C32 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:70-78`; `preflight_domain_with_require_auth_ok` | tesSUCCESS | verified |
| C33 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:80-84`; `preflight_metadata_empty_malformed` | temMALFORMED | verified |
| C34 | `include/xrpl/protocol/Protocol.h:254; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:82-84`; `preflight_metadata_max_ok` | tesSUCCESS | verified |
| C35 | `include/xrpl/protocol/Protocol.h:254; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:82-84`; `preflight_metadata_above_max_malformed` | temMALFORMED | verified |
| C36 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:88-91`; `preflight_max_amount_zero_malformed` | temMALFORMED | verified |
| C37 | `include/xrpl/protocol/Protocol.h:257; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:93-94`; `preflight_max_amount_at_63bit_max_ok` | tesSUCCESS | verified |
| C38 | `include/xrpl/protocol/Protocol.h:257; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:93-94`; `preflight_max_amount_above_63bit_malformed` | temMALFORMED | verified |
| C39 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:51-97; include/xrpl/protocol/detail/sfields.macro:40`; `preflight_asset_scale_unchecked` | tesSUCCESS for 0 and 255 | verified |
| C40 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:55-62`; `preflight_order_mutable_before_fee` | temINVALID_FLAG (mutable branch) | verified |
| C41 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:59-84`; `preflight_order_fee_before_domain_metadata_max` | temMALFORMED (fee branch) | verified |
| C42 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:70-94`; `preflight_order_domain_before_metadata_max` | temMALFORMED (domain branch) | verified |
| C43 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `generic_preclaim_failure_precedes_apply` | generic result passthrough, no effects | verified |
| C44 | `src/xrpld/app/tx/detail/Transactor.h:233-238; src/xrpld/app/tx/detail/MPTokenIssuanceCreate.h:53-66`; `inherited_preclaim_always_success` | tesSUCCESS | verified |
| C45 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:105-107`; `apply_missing_account_tec_internal` | tecINTERNAL, no effects | verified |
| C46 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:109-112`; `apply_prior_balance_below_reserve_insufficient` | tecINSUFFICIENT_RESERVE | verified |
| C47 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:109-112`; `apply_prior_balance_equal_reserve_ok` | tesSUCCESS | verified |
| C48 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:109-112`; `apply_prior_balance_absent_skips_reserve_check` | tesSUCCESS, reserve check skipped | verified |
| C49 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:119-125`; `apply_dir_insert_false_tec_dir_full` | tecDIR_FULL, only dir-insert attempt | verified |
| C50 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:119-158`; `apply_success_minimal_effects` | tesSUCCESS, minimal effect list in order | verified |
| C51 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:128`; `apply_universal_flags_stripped_from_stored` | stored flags 0x0000007e | verified |
| C52 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:134-150`; `apply_all_optional_fields_copied` | all six copy effects present | verified |
| C53 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:134-150`; `apply_absent_optional_fields_not_copied` | no copy effects | verified |
| C54 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:155-156`; `apply_owner_count_zero_to_one` | owner count 0 to 1 | verified |
| C55 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:155-156`; `apply_owner_count_five_to_six` | owner count 5 to 6 | verified |
| C56 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:28-180`; `flow_full_success_end_to_end` | tesSUCCESS | verified |
| C57 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:64-67`; `flow_preflight_failure_no_effects` | temMALFORMED, no effects | verified |
| C58 | `src/xrpld/app/tx/detail/MPTokenIssuanceCreate.cpp:99-159`; `never_deletes_or_transfers` | no deletion, transfer, or payment effect | verified |
| C59 | `src/xrpld/app/tx/detail/InvariantCheck.cpp:1525-1544`; `invariant_exactly_one_created_zero_deleted` | one created, zero deleted | verified |
