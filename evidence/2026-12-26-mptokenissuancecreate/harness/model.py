#!/usr/bin/env python3
"""Synthetic branch model of MPTokenIssuanceCreate at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
feature gates and flag mask in generic preflight, the transactor's own
preflight, generic preclaim checks plus the inherited preclaim, and the
create/doApply effects. Result strings are the TER names used by that
source; "format_ok" is a modelling label for the all-optional format.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
TF_MPT_CAN_LOCK = 0x00000002
TF_MPT_REQUIRE_AUTH = 0x00000004
TF_MPT_CAN_ESCROW = 0x00000008
TF_MPT_CAN_TRADE = 0x00000010
TF_MPT_CAN_TRANSFER = 0x00000020
TF_MPT_CAN_CLAWBACK = 0x00000040
ALLOWED_FLAGS = (TF_UNIVERSAL | TF_MPT_CAN_LOCK | TF_MPT_REQUIRE_AUTH
                 | TF_MPT_CAN_ESCROW | TF_MPT_CAN_TRADE | TF_MPT_CAN_TRANSFER
                 | TF_MPT_CAN_CLAWBACK)
CREATE_MASK = (~ALLOWED_FLAGS) & 0xFFFFFFFF
ALLOWED_MUTABLE = (0x00000002 | 0x00000004 | 0x00000008 | 0x00000010
                   | 0x00000020 | 0x00000040 | 0x00010000 | 0x00020000)
MUTABLE_MASK = (~ALLOWED_MUTABLE) & 0xFFFFFFFF
MAX_TRANSFER_FEE = 50000
MAX_METADATA_LENGTH = 1024
MAX_MPTOKEN_AMOUNT = 0x7FFFFFFFFFFFFFFF

TX_FIELDS = (("sfAssetScale", "soeOPTIONAL"),
             ("sfTransferFee", "soeOPTIONAL"),
             ("sfMaximumAmount", "soeOPTIONAL"),
             ("sfMPTokenMetadata", "soeOPTIONAL"),
             ("sfDomainID", "soeOPTIONAL"),
             ("sfMutableFlags", "soeOPTIONAL"))


def format_check(present_fields):
    """All six transaction-specific fields are soeOPTIONAL."""
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def extra_features(domain_present, mutable_present, permissioned_domains,
                   single_asset_vault, dynamic_mpt):
    """checkExtraFeatures: False becomes temDISABLED in generic dispatch."""
    if domain_present and not (permissioned_domains and single_asset_vault):
        return False
    if mutable_present and not dynamic_mpt:
        return False
    return True


def gate(feature_mptokens_v1, domain_present=False, mutable_present=False,
         permissioned_domains=True, single_asset_vault=True,
         dynamic_mpt=True):
    """Main feature gate first, then checkExtraFeatures."""
    if not feature_mptokens_v1:
        return "temDISABLED"
    if not extra_features(domain_present, mutable_present,
                          permissioned_domains, single_asset_vault,
                          dynamic_mpt):
        return "temDISABLED"
    return "tesSUCCESS"


def flag_check(flags, feature_batch=True):
    """preflight0 mask check, then preflight1 inner-batch feature check."""
    if flags & CREATE_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(flags=0, mutable_flags=None, transfer_fee=None,
                  domain_id=None, metadata_length=None, maximum_amount=None,
                  asset_scale=None):
    """Own preflight in source order. domain_id 0 models beast::zero;
    asset_scale is accepted as an argument but never read, as in source."""
    del asset_scale
    if mutable_flags is not None:
        if mutable_flags == 0 or mutable_flags & MUTABLE_MASK:
            return "temINVALID_FLAG"
    if transfer_fee is not None:
        if transfer_fee > MAX_TRANSFER_FEE:
            return "temBAD_TRANSFER_FEE"
        if transfer_fee > 0 and not flags & TF_MPT_CAN_TRANSFER:
            return "temMALFORMED"
    if domain_id is not None:
        if domain_id == 0:
            return "temMALFORMED"
        if not flags & TF_MPT_REQUIRE_AUTH:
            return "temMALFORMED"
    if metadata_length is not None:
        if metadata_length == 0 or metadata_length > MAX_METADATA_LENGTH:
            return "temMALFORMED"
    if maximum_amount is not None:
        if maximum_amount == 0 or maximum_amount > MAX_MPTOKEN_AMOUNT:
            return "temMALFORMED"
    return "tesSUCCESS"


def inherited_preclaim():
    """No own preclaim override; the base implementation succeeds."""
    return "tesSUCCESS"


def create(account_present=True, prior_balance=None, reserve_for_next=100,
           dir_insert_ok=True, flags=0, sequence=7, owner_count=1,
           maximum_amount=None, asset_scale=None, transfer_fee=None,
           metadata_length=None, domain_id=None, mutable_flags=None):
    """create() in source order. Returns (result, effects tuple).
    reserve_for_next models accountReserve(ownerCount + 1)."""
    if not account_present:
        return ("tecINTERNAL", ())
    if prior_balance is not None and prior_balance < reserve_for_next:
        return ("tecINSUFFICIENT_RESERVE", ())
    if not dir_insert_ok:
        return ("tecDIR_FULL", ("dir_insert_attempted",))
    stored_flags = flags & ~TF_UNIVERSAL & 0xFFFFFFFF
    effects = ["dir_insert_owner_dir",
               "insert_issuance_flags_0x%08x" % stored_flags,
               "issuer_is_account", "outstanding_amount_0",
               "owner_node_set", "sequence_%d" % sequence]
    if maximum_amount is not None:
        effects.append("maximum_amount_copied")
    if asset_scale is not None:
        effects.append("asset_scale_copied")
    if transfer_fee is not None:
        effects.append("transfer_fee_copied")
    if metadata_length is not None:
        effects.append("metadata_copied")
    if domain_id is not None:
        effects.append("domain_id_copied")
    if mutable_flags is not None:
        effects.append("mutable_flags_copied")
    effects.append("owner_count_%d_to_%d" % (owner_count, owner_count + 1))
    return ("tesSUCCESS", tuple(effects))


def apply_flow(feature_mptokens_v1=True, flags=0, feature_batch=True,
               permissioned_domains=True, single_asset_vault=True,
               dynamic_mpt=True, generic_preclaim="tesSUCCESS",
               mutable_flags=None, transfer_fee=None, domain_id=None,
               metadata_length=None, maximum_amount=None, asset_scale=None,
               **create_kwargs):
    """Gate, extra features, flags, own preflight, generic preclaim,
    inherited preclaim, then create via doApply."""
    result = gate(feature_mptokens_v1, domain_id is not None,
                  mutable_flags is not None, permissioned_domains,
                  single_asset_vault, dynamic_mpt)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(flags, mutable_flags, transfer_fee, domain_id,
                           metadata_length, maximum_amount, asset_scale)
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    result = inherited_preclaim()
    if result != "tesSUCCESS":
        return (result, ())
    return create(flags=flags, maximum_amount=maximum_amount,
                  asset_scale=asset_scale, transfer_fee=transfer_fee,
                  metadata_length=metadata_length, domain_id=domain_id,
                  mutable_flags=mutable_flags, **create_kwargs)


def check(case, detail, condition):
    return {"case": case, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, gates, flags.
    add(check("format_no_fields_present_ok",
              "no transaction-specific field present: all optional",
              format_check(set()) == "format_ok"))
    add(check("format_all_six_optional_fields",
              "macro lists exactly six fields, every one soeOPTIONAL",
              len(TX_FIELDS) == 6
              and all(s == "soeOPTIONAL" for _, s in TX_FIELDS)))
    add(check("gate_mptokensv1_off_tem_disabled",
              "featureMPTokensV1 off -> temDISABLED",
              gate(False) == "temDISABLED"))
    add(check("gate_domain_without_permissioned_domains_disabled",
              "DomainID present, PermissionedDomains off -> temDISABLED",
              gate(True, domain_present=True,
                   permissioned_domains=False) == "temDISABLED"))
    add(check("gate_domain_without_single_asset_vault_disabled",
              "DomainID present, SingleAssetVault off -> temDISABLED",
              gate(True, domain_present=True,
                   single_asset_vault=False) == "temDISABLED"))
    add(check("gate_domain_with_both_features_passes",
              "DomainID with both features on -> gate passes",
              gate(True, domain_present=True) == "tesSUCCESS"))
    add(check("gate_mutable_without_dynamic_mpt_disabled",
              "MutableFlags present, DynamicMPT off -> temDISABLED",
              gate(True, mutable_present=True,
                   dynamic_mpt=False) == "temDISABLED"))
    add(check("gate_mutable_with_dynamic_mpt_passes",
              "MutableFlags with DynamicMPT on -> gate passes",
              gate(True, mutable_present=True) == "tesSUCCESS"))
    add(check("gate_main_off_precedes_extra_and_flags",
              "main gate off masks extra-feature and flag failures",
              apply_flow(feature_mptokens_v1=False, flags=0x1,
                         domain_id=42,
                         permissioned_domains=False)[0] == "temDISABLED"))
    add(check("gate_extra_precedes_flag_mask",
              "extra-feature failure precedes invalid-flag check",
              apply_flow(flags=0x1, mutable_flags=0x2,
                         dynamic_mpt=False)[0] == "temDISABLED"))
    add(check("flags_zero_pass",
              "flags=0 passes mask check",
              flag_check(0) == "tesSUCCESS"))
    add(check("flags_all_six_mpt_bits_pass",
              "CanLock|RequireAuth|CanEscrow|CanTrade|CanTransfer|"
              "CanClawback (0x7e) passes",
              flag_check(0x7E) == "tesSUCCESS"))
    add(check("flags_locked_bit_invalid",
              "0x00000001 (lsfMPTLocked, intentionally omitted) invalid",
              flag_check(0x00000001) == "temINVALID_FLAG"))
    add(check("flags_bit7_invalid",
              "flags=0x00000080, first bit above allowed set, invalid",
              flag_check(0x80) == "temINVALID_FLAG"))
    add(check("flags_universal_bits_pass",
              "tfFullyCanonicalSig alone passes mask check",
              flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, False) == "temINVALID_FLAG"))
    add(check("flags_all_bits_invalid",
              "flags=0xFFFFFFFF -> temINVALID_FLAG",
              flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))

    # Own preflight: mutable flags.
    add(check("preflight_mutable_absent_ok",
              "MutableFlags absent -> no mutable check",
              own_preflight() == "tesSUCCESS"))
    add(check("preflight_mutable_zero_invalid",
              "MutableFlags present as 0 -> temINVALID_FLAG",
              own_preflight(mutable_flags=0) == "temINVALID_FLAG"))
    add(check("preflight_mutable_all_allowed_bits_ok",
              "all eight allowed mutable bits together pass",
              own_preflight(mutable_flags=ALLOWED_MUTABLE) == "tesSUCCESS"))
    add(check("preflight_mutable_bit0_invalid",
              "mutable bit 0x00000001 not in allowed set -> invalid",
              own_preflight(mutable_flags=0x1) == "temINVALID_FLAG"))
    add(check("preflight_mutable_metadata_bit_ok",
              "mutable 0x00010000 (metadata) alone passes",
              own_preflight(mutable_flags=0x10000) == "tesSUCCESS"))
    add(check("preflight_mutable_gap_bit_invalid",
              "mutable 0x00000080 in the gap -> temINVALID_FLAG",
              own_preflight(mutable_flags=0x80) == "temINVALID_FLAG"))

    # Own preflight: transfer fee.
    add(check("preflight_fee_zero_without_transfer_ok",
              "fee 0 without CanTransfer passes (only fee>0 is gated)",
              own_preflight(transfer_fee=0) == "tesSUCCESS"))
    add(check("preflight_fee_one_without_transfer_malformed",
              "fee 1 without tfMPTCanTransfer -> temMALFORMED",
              own_preflight(transfer_fee=1) == "temMALFORMED"))
    add(check("preflight_fee_one_with_transfer_ok",
              "fee 1 with tfMPTCanTransfer passes",
              own_preflight(flags=TF_MPT_CAN_TRANSFER,
                            transfer_fee=1) == "tesSUCCESS"))
    add(check("preflight_fee_max_with_transfer_ok",
              "fee 50000 (maxTransferFee) with CanTransfer passes",
              own_preflight(flags=TF_MPT_CAN_TRANSFER,
                            transfer_fee=MAX_TRANSFER_FEE) == "tesSUCCESS"))
    add(check("preflight_fee_above_max_bad_transfer_fee",
              "fee 50001 -> temBAD_TRANSFER_FEE even with CanTransfer",
              own_preflight(flags=TF_MPT_CAN_TRANSFER,
                            transfer_fee=MAX_TRANSFER_FEE + 1)
              == "temBAD_TRANSFER_FEE"))
    add(check("preflight_fee_above_max_precedes_transfer_check",
              "fee 50001 without CanTransfer: bad-fee code wins",
              own_preflight(transfer_fee=MAX_TRANSFER_FEE + 1)
              == "temBAD_TRANSFER_FEE"))

    # Own preflight: domain, metadata, maximum amount, asset scale.
    add(check("preflight_domain_zero_malformed",
              "DomainID zero -> temMALFORMED even with RequireAuth",
              own_preflight(flags=TF_MPT_REQUIRE_AUTH,
                            domain_id=0) == "temMALFORMED"))
    add(check("preflight_domain_without_require_auth_malformed",
              "nonzero DomainID without tfMPTRequireAuth -> temMALFORMED",
              own_preflight(domain_id=42) == "temMALFORMED"))
    add(check("preflight_domain_with_require_auth_ok",
              "nonzero DomainID with tfMPTRequireAuth passes",
              own_preflight(flags=TF_MPT_REQUIRE_AUTH,
                            domain_id=42) == "tesSUCCESS"))
    add(check("preflight_metadata_empty_malformed",
              "metadata length 0 -> temMALFORMED",
              own_preflight(metadata_length=0) == "temMALFORMED"))
    add(check("preflight_metadata_max_ok",
              "metadata length 1024 passes",
              own_preflight(metadata_length=MAX_METADATA_LENGTH)
              == "tesSUCCESS"))
    add(check("preflight_metadata_above_max_malformed",
              "metadata length 1025 -> temMALFORMED",
              own_preflight(metadata_length=MAX_METADATA_LENGTH + 1)
              == "temMALFORMED"))
    add(check("preflight_max_amount_zero_malformed",
              "MaximumAmount 0 -> temMALFORMED",
              own_preflight(maximum_amount=0) == "temMALFORMED"))
    add(check("preflight_max_amount_at_63bit_max_ok",
              "MaximumAmount 2^63-1 passes",
              own_preflight(maximum_amount=MAX_MPTOKEN_AMOUNT)
              == "tesSUCCESS"))
    add(check("preflight_max_amount_above_63bit_malformed",
              "MaximumAmount 2^63 -> temMALFORMED",
              own_preflight(maximum_amount=MAX_MPTOKEN_AMOUNT + 1)
              == "temMALFORMED"))
    add(check("preflight_asset_scale_unchecked",
              "AssetScale 0 and 255 both pass: no scale check in source",
              own_preflight(asset_scale=0) == "tesSUCCESS"
              and own_preflight(asset_scale=255) == "tesSUCCESS"))
    add(check("preflight_order_mutable_before_fee",
              "bad mutable flags and bad fee: temINVALID_FLAG first",
              own_preflight(mutable_flags=0,
                            transfer_fee=MAX_TRANSFER_FEE + 1)
              == "temINVALID_FLAG"))
    add(check("preflight_order_fee_before_domain_metadata_max",
              "fee failure precedes domain, metadata, maximum checks",
              own_preflight(transfer_fee=1, domain_id=0,
                            metadata_length=0, maximum_amount=0)
              == "temMALFORMED"))
    add(check("preflight_order_domain_before_metadata_max",
              "domain failure precedes metadata and maximum checks "
              "(same code, order by source position)",
              own_preflight(domain_id=0, metadata_length=0,
                            maximum_amount=0) == "temMALFORMED"))

    # Preclaim: generic ordering, inherited own preclaim.
    add(check("generic_preclaim_failure_precedes_apply",
              "generic check failure returned, create never runs",
              apply_flow(generic_preclaim="temBAD_SEQUENCE")
              == ("temBAD_SEQUENCE", ())))
    add(check("inherited_preclaim_always_success",
              "no own preclaim override; base returns tesSUCCESS",
              inherited_preclaim() == "tesSUCCESS"))

    # create()/doApply.
    add(check("apply_missing_account_tec_internal",
              "account entry absent -> tecINTERNAL, no effects",
              create(account_present=False) == ("tecINTERNAL", ())))
    add(check("apply_prior_balance_below_reserve_insufficient",
              "priorBalance below reserve(ownerCount+1) -> "
              "tecINSUFFICIENT_RESERVE",
              create(prior_balance=99, reserve_for_next=100)
              == ("tecINSUFFICIENT_RESERVE", ())))
    add(check("apply_prior_balance_equal_reserve_ok",
              "priorBalance equal to reserve passes (strict < check)",
              create(prior_balance=100, reserve_for_next=100)[0]
              == "tesSUCCESS"))
    add(check("apply_prior_balance_absent_skips_reserve_check",
              "no priorBalance: reserve check skipped entirely",
              create(prior_balance=None, reserve_for_next=10 ** 9)[0]
              == "tesSUCCESS"))
    add(check("apply_dir_insert_false_tec_dir_full",
              "dirInsert fails -> tecDIR_FULL, no insert or increment",
              create(dir_insert_ok=False)
              == ("tecDIR_FULL", ("dir_insert_attempted",))))
    add(check("apply_success_minimal_effects",
              "minimal success: dir insert, issuance insert with flags 0, "
              "issuer, outstanding 0, owner node, sequence, owner +1",
              create() == ("tesSUCCESS",
                           ("dir_insert_owner_dir",
                            "insert_issuance_flags_0x00000000",
                            "issuer_is_account", "outstanding_amount_0",
                            "owner_node_set", "sequence_7",
                            "owner_count_1_to_2"))))
    add(check("apply_universal_flags_stripped_from_stored",
              "stored sfFlags = tx flags & ~tfUniversal",
              "insert_issuance_flags_0x0000007e" in create(
                  flags=TF_UNIVERSAL | 0x7E)[1]))
    add(check("apply_all_optional_fields_copied",
              "each present optional field is copied to the entry",
              all(e in create(maximum_amount=5, asset_scale=2,
                              transfer_fee=3, metadata_length=4,
                              domain_id=42, mutable_flags=0x2)[1]
                  for e in ("maximum_amount_copied", "asset_scale_copied",
                            "transfer_fee_copied", "metadata_copied",
                            "domain_id_copied", "mutable_flags_copied"))))
    add(check("apply_absent_optional_fields_not_copied",
              "absent optional fields add no copy effect",
              not any(e.endswith("_copied") for e in create()[1])))
    add(check("apply_owner_count_zero_to_one",
              "owner count 0 -> 1 on success",
              "owner_count_0_to_1" in create(owner_count=0)[1]))
    add(check("apply_owner_count_five_to_six",
              "owner count 5 -> 6 (increment is exactly 1)",
              "owner_count_5_to_6" in create(owner_count=5)[1]))
    add(check("flow_full_success_end_to_end",
              "gates, flags, preflight, preclaim, create all pass",
              apply_flow(flags=TF_MPT_CAN_TRANSFER | TF_MPT_REQUIRE_AUTH,
                         transfer_fee=10, domain_id=42,
                         metadata_length=3, maximum_amount=100,
                         asset_scale=1)[0] == "tesSUCCESS"))
    add(check("flow_preflight_failure_no_effects",
              "preflight temMALFORMED propagates, create never runs",
              apply_flow(transfer_fee=1) == ("temMALFORMED", ())))

    # Negative space and invariant.
    success_effects = create(owner_count=2)[1]
    add(check("never_deletes_or_transfers",
              "success effects contain no deletion, transfer, or payment",
              not any("delete" in e or "transfer" in e or "pay" in e
                      for e in success_effects)))
    add(check("invariant_exactly_one_created_zero_deleted",
              "create privilege invariant: one issuance created, "
              "none deleted",
              sum(1 for e in success_effects
                  if e.startswith("insert_issuance")) == 1
              and not any("delete" in e or "erase" in e
                          for e in success_effects)))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
