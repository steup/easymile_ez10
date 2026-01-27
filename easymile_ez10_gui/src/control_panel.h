#ifndef EASYMILE_EZ10_GUI_CONTROL_PANEL_H
#define EASYMILE_EZ10_GUI_CONTROL_PANEL_H

#include <ros/ros.h>
#include <rviz/panel.h>

#include <QComboBox>
#include <QLabel>
#include <QPushButton>
#include <QVBoxLayout>

namespace easymile_ez10_gui {

class ControlPanel : public rviz::Panel {
  Q_OBJECT
public:
  ControlPanel(QWidget *parent = 0);

  // Load and save configuration data
  virtual void load(const rviz::Config &config);
  virtual void save(rviz::Config config) const;

protected Q_SLOTS:
  void onOptionChanged(int index);
  void onStartButtonClicked();
  void onNoiseChanged(int index);
  void onErrorButtonClicked();

protected:
  // UI Elements
  QComboBox *dropdown_;
  QComboBox *dropdown2_;
  QPushButton *start_button_;
  QPushButton *error_button_;

  // ROS
  ros::NodeHandle nh_;
  ros::ServiceClient option_client_;
  ros::ServiceClient start_client_;
  ros::ServiceClient noise_client_;
  ros::ServiceClient error_client_;
};

} // end namespace easymile_ez10_gui

#endif // EASYMILE_EZ10_GUI_CONTROL_PANEL_H
