from django.contrib.auth.models import AnonymousUser
from django.test.client import RequestFactory
from django.test.utils import override_settings

from unfold.settings import CONFIG_DEFAULTS
from unfold.sites import UnfoldAdminSite


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COLORS": {
                "primary": {
                    50: "#f0f9ff",
                    100: "#e0f2fe",
                    200: "#bae6fd",
                    300: "#7dd3fc",
                    400: "#38bdf8",
                    500: "#0ea5e9",
                    600: "#0284c7",
                    700: "#0369a1",
                    800: "#075985",
                    900: "#0c4a6e",
                    950: "#082f49",
                }
            },
        },
    }
)
def test_colors_hex_to_rgb():
    admin_site = UnfoldAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)

    assert "colors" in context
    assert "primary" in context["colors"]

    assert context["colors"]["primary"][50] == "rgb(240, 249, 255)"
    assert context["colors"]["primary"][100] == "rgb(224, 242, 254)"
    assert context["colors"]["primary"][200] == "rgb(186, 230, 253)"
    assert context["colors"]["primary"][300] == "rgb(125, 211, 252)"
    assert context["colors"]["primary"][400] == "rgb(56, 189, 248)"
    assert context["colors"]["primary"][500] == "rgb(14, 165, 233)"
    assert context["colors"]["primary"][600] == "rgb(2, 132, 199)"
    assert context["colors"]["primary"][700] == "rgb(3, 105, 161)"
    assert context["colors"]["primary"][800] == "rgb(7, 89, 133)"
    assert context["colors"]["primary"][900] == "rgb(12, 74, 110)"
    assert context["colors"]["primary"][950] == "rgb(8, 47, 73)"


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COLORS": {
                "primary": {
                    50: "240 249 255",
                    100: "224 242 254",
                    200: "186 230 253",
                    300: "125 211 252",
                    400: "56 189 248",
                    500: "14 165 233",
                    600: "2 132 199",
                    700: "3 105 161",
                    800: "7 89 133",
                    900: "12 74 110",
                    950: "8 47 73",
                }
            },
        },
    }
)
def test_colors_rgb():
    admin_site = UnfoldAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)
    assert "colors" in context
    assert "primary" in context["colors"]

    assert context["colors"]["primary"][50] == "rgb(240, 249, 255)"
    assert context["colors"]["primary"][100] == "rgb(224, 242, 254)"
    assert context["colors"]["primary"][200] == "rgb(186, 230, 253)"
    assert context["colors"]["primary"][300] == "rgb(125, 211, 252)"
    assert context["colors"]["primary"][400] == "rgb(56, 189, 248)"
    assert context["colors"]["primary"][500] == "rgb(14, 165, 233)"
    assert context["colors"]["primary"][600] == "rgb(2, 132, 199)"
    assert context["colors"]["primary"][700] == "rgb(3, 105, 161)"
    assert context["colors"]["primary"][800] == "rgb(7, 89, 133)"
    assert context["colors"]["primary"][900] == "rgb(12, 74, 110)"
    assert context["colors"]["primary"][950] == "rgb(8, 47, 73)"


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COLORS": {
                "primary": {
                    50: "240, 249, 255",
                    100: "224, 242, 254",
                    200: "186, 230, 253",
                    300: "125, 211, 252",
                    400: "56, 189, 248",
                    500: "14, 165, 233",
                    600: "2, 132, 199",
                    700: "3, 105, 161",
                    800: "7, 89, 133",
                    900: "12, 74, 110",
                    950: "8, 47, 73",
                }
            },
        },
    }
)
def test_colors_rgb_with_commas():
    admin_site = UnfoldAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)
    assert "colors" in context
    assert "primary" in context["colors"]

    assert context["colors"]["primary"][50] == "rgb(240, 249, 255)"
    assert context["colors"]["primary"][100] == "rgb(224, 242, 254)"
    assert context["colors"]["primary"][200] == "rgb(186, 230, 253)"
    assert context["colors"]["primary"][300] == "rgb(125, 211, 252)"
    assert context["colors"]["primary"][400] == "rgb(56, 189, 248)"
    assert context["colors"]["primary"][500] == "rgb(14, 165, 233)"
    assert context["colors"]["primary"][600] == "rgb(2, 132, 199)"
    assert context["colors"]["primary"][700] == "rgb(3, 105, 161)"
    assert context["colors"]["primary"][800] == "rgb(7, 89, 133)"
    assert context["colors"]["primary"][900] == "rgb(12, 74, 110)"
    assert context["colors"]["primary"][950] == "rgb(8, 47, 73)"


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COLORS": {
                "primary": {
                    50: "rgb(240, 249, 255)",
                    100: "rgb(224, 242, 254)",
                    200: "rgb(186, 230, 253)",
                    300: "rgb(125, 211, 252)",
                    400: "rgb(56, 189, 248)",
                    500: "rgb(14, 165, 233)",
                    600: "rgb(2, 132, 199)",
                    700: "rgb(3, 105, 161)",
                    800: "rgb(7, 89, 133)",
                    900: "rgb(12, 74, 110)",
                    950: "rgb(8, 47, 73)",
                }
            },
        },
    }
)
def test_colors_full_rgb_conversion():
    admin_site = UnfoldAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)
    assert "colors" in context
    assert "primary" in context["colors"]

    assert context["colors"]["primary"][50] == "rgb(240, 249, 255)"
    assert context["colors"]["primary"][100] == "rgb(224, 242, 254)"
    assert context["colors"]["primary"][200] == "rgb(186, 230, 253)"
    assert context["colors"]["primary"][300] == "rgb(125, 211, 252)"
    assert context["colors"]["primary"][400] == "rgb(56, 189, 248)"
    assert context["colors"]["primary"][500] == "rgb(14, 165, 233)"
    assert context["colors"]["primary"][600] == "rgb(2, 132, 199)"
    assert context["colors"]["primary"][700] == "rgb(3, 105, 161)"
    assert context["colors"]["primary"][800] == "rgb(7, 89, 133)"
    assert context["colors"]["primary"][900] == "rgb(12, 74, 110)"
    assert context["colors"]["primary"][950] == "rgb(8, 47, 73)"


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "THEME_ACCENT": "blue",
        },
    }
)
def test_color_accent():
    admin_site = UnfoldAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)

    assert "colors" in context
    assert "primary" in context["colors"]

    assert context["colors"]["primary"][50] == "oklch(97% .014 254.604)"
    assert context["colors"]["primary"][100] == "oklch(93.2% .032 255.585)"
    assert context["colors"]["primary"][200] == "oklch(88.2% .059 254.128)"
    assert context["colors"]["primary"][300] == "oklch(80.9% .105 251.813)"
    assert context["colors"]["primary"][400] == "oklch(70.7% .165 254.624)"
    assert context["colors"]["primary"][500] == "oklch(62.3% .214 259.815)"
    assert context["colors"]["primary"][600] == "oklch(54.6% .245 262.881)"
    assert context["colors"]["primary"][700] == "oklch(48.8% .243 264.376)"
    assert context["colors"]["primary"][800] == "oklch(42.4% .199 265.638)"
    assert context["colors"]["primary"][900] == "oklch(37.9% .146 265.522)"
    assert context["colors"]["primary"][950] == "oklch(28.2% .091 267.935)"


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "THEME_BASE": "slate",
        },
    }
)
def test_color_base():
    admin_site = UnfoldAdminSite()
    request = RequestFactory().get("/rand")
    request.user = AnonymousUser()
    context = admin_site.each_context(request)

    assert "colors" in context
    assert "base" in context["colors"]

    assert context["colors"]["base"][50] == "oklch(98.4% .003 247.858)"
    assert context["colors"]["base"][100] == "oklch(96.8% .007 247.896)"
    assert context["colors"]["base"][200] == "oklch(92.9% .013 255.508)"
    assert context["colors"]["base"][300] == "oklch(86.9% .022 252.894)"
    assert context["colors"]["base"][400] == "oklch(70.4% .04 256.788)"
    assert context["colors"]["base"][500] == "oklch(55.4% .046 257.417)"
    assert context["colors"]["base"][600] == "oklch(44.6% .043 257.281)"
    assert context["colors"]["base"][700] == "oklch(37.2% .044 257.287)"
    assert context["colors"]["base"][800] == "oklch(27.9% .041 260.031)"
    assert context["colors"]["base"][900] == "oklch(20.8% .042 265.755)"
    assert context["colors"]["base"][950] == "oklch(12.9% .042 264.695)"
