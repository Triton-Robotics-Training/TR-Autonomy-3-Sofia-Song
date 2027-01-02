from setuptools import find_packages, setup

package_name = 'your_solution'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sofiasong',
    maintainer_email='songsofia839@gmail.com',
    description='ROS 2 package for Triton Robotics Autonomy',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'tf_broadcaster = your_solution.tf_broadcaster:main',
            'calc_error = calc_error.calc_error:main',
        ],
    },
)
