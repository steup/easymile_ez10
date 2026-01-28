#include <QHBoxLayout>
#include <QLabel>
#include <QVBoxLayout>

#include "control_panel.h"
#include <std_srvs/Trigger.h>
#include <std_srvs/SetBool.h>

namespace easymile_ez10_gui {

ControlPanel::ControlPanel(QWidget *parent) : rviz::Panel(parent) {
  // Initialize ROS clients
  option_client_ = nh_.serviceClient<std_srvs::SetBool>("/vehicle_1/auto_drive/switch");
  start_client_ = nh_.serviceClient<std_srvs::Trigger>("/vehicle_1/start");
  noise_client_ = nh_.serviceClient<std_srvs::SetBool>("/vehicle_1/ekf/noise");
  error_client_ = nh_.serviceClient<std_srvs::Trigger>("/vehicle_1/ekf/error");

  // UI Setup
  QVBoxLayout *layout = new QVBoxLayout;

  // Dropdown
  QHBoxLayout *dropdown_layout = new QHBoxLayout;
  dropdown_layout->addWidget(new QLabel("Select Route:"));
  dropdown_ = new QComboBox;
  dropdown_->addItem("Outer"); // Index 0 -> False
  dropdown_->addItem("8"); // Index 1 -> True
  dropdown_layout->addWidget(dropdown_);
  layout->addLayout(dropdown_layout);

  // Start Button
  start_button_ = new QPushButton("Start/Stop");
  layout->addWidget(start_button_);

  QHBoxLayout *dropdown_layout2 = new QHBoxLayout;
  dropdown_layout2->addWidget(new QLabel("Select Noise:"));
  dropdown2_ = new QComboBox;
  dropdown2_->addItem("Good"); // Index 0 -> False
  dropdown2_->addItem("Bad"); // Index 1 -> True
  dropdown_layout2->addWidget(dropdown2_);
  layout->addLayout(dropdown_layout2);
  
  error_button_ = new QPushButton("Localization Error");
  layout->addWidget(error_button_);

  setLayout(layout);

  // Connect signals
  connect(dropdown_, SIGNAL(currentIndexChanged(int)), this,
          SLOT(onOptionChanged(int)));
  connect(start_button_, SIGNAL(clicked()), this, SLOT(onStartButtonClicked()));
  connect(dropdown2_, SIGNAL(currentIndexChanged(int)), this,
          SLOT(onNoiseChanged(int)));
  connect(error_button_, SIGNAL(clicked()), this, SLOT(onErrorButtonClicked()));
}

void ControlPanel::onOptionChanged(int index) {
  ROS_INFO_STREAM(
      "Option changed to: " << dropdown_->itemText(index).toStdString());

  std_srvs::SetBool srv;
  // If index is 1 ("Eight"), set to true; if 0 ("Outer"), set to false
  srv.request.data = (index == 1);

  if (option_client_.call(srv)) {
    ROS_INFO_STREAM(
        "Successfully called option service: " << srv.response.message);
  } else {
    ROS_ERROR("Failed to call option service");
  }
}

void ControlPanel::onStartButtonClicked() {
  ROS_INFO("Start button clicked");
  std_srvs::Trigger srv;
  if (start_client_.call(srv)) {
    ROS_INFO("Successfully called start service");
  } else {
    ROS_ERROR("Failed to call start service");
  }
}

void ControlPanel::onNoiseChanged(int index) {
  ROS_INFO_STREAM(
      "EKF Localization Noise changed to: " << dropdown2_->itemText(index).toStdString());

  std_srvs::SetBool srv;
  // If index is 1 ("Eight"), set to true; if 0 ("Outer"), set to false
  srv.request.data = (index == 1);

  if (noise_client_.call(srv)) {
    ROS_INFO_STREAM(
        "Successfully called noise service: " << srv.response.message);
  } else {
    ROS_ERROR("Failed to call noise service");
  }
}

void ControlPanel::onErrorButtonClicked() {
  ROS_INFO("Error button clicked");
  std_srvs::Trigger srv;
  if (error_client_.call(srv)) {
    ROS_INFO("Successfully called error service");
  } else {
    ROS_ERROR("Failed to call error service");
  }
}

void ControlPanel::save(rviz::Config config) const {
  rviz::Panel::save(config);
  config.mapSetValue("OptionIndex", dropdown_->currentIndex());
}

void ControlPanel::load(const rviz::Config &config) {
  rviz::Panel::load(config);
  int index;
  if (config.mapGetInt("OptionIndex", &index)) {
    dropdown_->setCurrentIndex(index);
  }
}

} // end namespace easymile_ez10_gui

#include <pluginlib/class_list_macros.h>
PLUGINLIB_EXPORT_CLASS(easymile_ez10_gui::ControlPanel, rviz::Panel)
