from printino.cad.spec import CadSpec, Dimensions, HoleSpecification

TEST_CASES = [
    {
        "name": "hexagonal_nut",
        "spec": CadSpec(
            object_type="hexagonal nut",
            description=(
                "Create a hexagonal nut for an M10 bolt. "
                "The nut should have a 17 mm width across flats, "
                "a height of 8 mm and a central 10.2 mm diameter "
                "hole. Use millimeters. Do not model threads."
            ),
            holes=[HoleSpecification(diameter=10.2, count=1)],
            additional_parameters={"width_across_flats": 17, "height": 8},
        ),
    },
    {
        "name": "washer",
        "spec": CadSpec(
            object_type="washer",
            description=(
                "Create a washer for an M8 bolt. The washer should "
                "have an outer diameter of 20 mm, an inner hole "
                "diameter of 8.5 mm and a thickness of 2 mm."
            ),
            dimensions=Dimensions(x=20, y=20, z=2),
            holes=[HoleSpecification(diameter=8.5, count=1)],
        ),
    },
    {
        "name": "pipe_sleeve",
        "spec": CadSpec(
            object_type="pipe sleeve",
            description=(
                "Create a hollow cylindrical sleeve for a pipe "
                "with an outer diameter of 25 mm. The sleeve "
                "should have an inner diameter of 25.5 mm, an "
                "outer diameter of 35 mm and a length of 40 mm."
            ),
            dimensions=Dimensions(x=35, y=35, z=40),
            holes=[HoleSpecification(diameter=25.5, count=1)],
        ),
    },
    {
        "name": "pipe_adapter",
        "spec": CadSpec(
            object_type="pipe adapter",
            description=(
                "Create a cylindrical adapter connecting a 20 mm "
                "diameter tube to a 30 mm diameter tube. The "
                "adapter should be 50 mm long, hollow, with a "
                "2 mm wall thickness."
            ),
            wall_thickness=2,
            additional_parameters={
                "length": 50,
                "small_tube_diameter": 20,
                "large_tube_diameter": 30,
            },
        ),
    },
    {
        "name": "salt_shaker_coaster",
        "spec": CadSpec(
            object_type="coaster",
            description=(
                "Create a creative 3D printable coaster for a "
                "salt shaker with a bottom diameter of 45 mm. "
                "It should have a recessed circular area with "
                "a diameter of 48 mm, a thickness of 4 mm "
                "and a decorative outer edge. Overall diameter "
                "must not exceed 80 mm."
            ),
            additional_parameters={
                "recess_diameter": 48,
                "thickness": 4,
                "max_overall_diameter": 80,
            },
        ),
    },
    {
        "name": "phone_stand",
        "spec": CadSpec(
            object_type="phone stand",
            description=(
                "Create a 3D printable phone stand for a "
                "smartphone that is 75 mm wide and 10 mm thick. "
                "The stand should support the phone at "
                "approximately a 65 degree angle, have a rear "
                "support and a bottom lip. Overall width "
                "should be 90 mm."
            ),
            additional_parameters={
                "phone_width": 75,
                "phone_thickness": 10,
                "support_angle_deg": 65,
                "overall_width": 90,
            },
        ),
    },
    {
        "name": "cable_clip",
        "spec": CadSpec(
            object_type="cable clip",
            description=(
                "Create a cable clip for a cable with a "
                "diameter of 6 mm. It should be mounted using "
                "a 4 mm screw hole, with a base 20 mm wide, "
                "25 mm long and 3 mm thick."
            ),
            holes=[HoleSpecification(diameter=4, count=1)],
            additional_parameters={
                "cable_diameter": 6,
                "base_width": 20,
                "base_length": 25,
                "base_thickness": 3,
            },
        ),
    },
    {
        "name": "storage_box",
        "spec": CadSpec(
            object_type="storage box",
            description=(
                "Create a small rectangular storage box with "
                "outer dimensions of 80 x 60 x 40 mm. The "
                "wall thickness should be 2 mm. Include a "
                "removable lid with a simple fitting mechanism."
            ),
            dimensions=Dimensions(x=80, y=60, z=40),
            wall_thickness=2,
        ),
    },
    {
        "name": "spacer",
        "spec": CadSpec(
            object_type="spacer",
            description=(
                "Create a cylindrical spacer with an outer "
                "diameter of 18 mm, an inner diameter of "
                "8.2 mm and a height of 12 mm."
            ),
            dimensions=Dimensions(x=18, y=18, z=12),
            holes=[HoleSpecification(diameter=8.2, count=1)],
        ),
    },
    {
        "name": "desktop_organizer",
        "spec": CadSpec(
            object_type="desktop organizer",
            description=(
                "Create a creative desktop organizer for three "
                "pens and small office accessories. It should "
                "have three cylindrical pen compartments with "
                "an inner diameter of 12 mm and a depth of "
                "100 mm. Overall dimensions must fit within "
                "120 x 60 x 110 mm. Include a small compartment "
                "for paper clips."
            ),
            additional_parameters={
                "pen_compartments": 3,
                "pen_compartment_inner_diameter": 12,
                "pen_compartment_depth": 100,
                "max_x": 120,
                "max_y": 60,
                "max_z": 110,
            },
        ),
    },
]
